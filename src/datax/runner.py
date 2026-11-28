"""Linux subprocess execution with bounded logging and process-group cancellation."""

from __future__ import annotations

import json
import os
import queue
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time
import uuid
from collections import deque
from collections.abc import Callable
from pathlib import Path

from datax.config import PLUGIN_NAME, ensure_json
from datax.exceptions import (
    DataXCancelledError,
    DataXConfigError,
    DataXEnvironmentError,
    DataXExecutionError,
    DataXTimeoutError,
)
from datax.security import SecretRedactor

CONSOLE_LOGBACK = """<?xml version="1.0" encoding="UTF-8"?>
<configuration>
  <appender name="STDOUT" class="ch.qos.logback.core.ConsoleAppender">
    <encoder><charset>UTF-8</charset>
      <pattern>%d{yyyy-MM-dd HH:mm:ss.SSS} [%thread] %-5level %logger{0} - %msg%n</pattern>
    </encoder>
  </appender>
  <root level="INFO"><appender-ref ref="STDOUT" /></root>
</configuration>
"""
MAX_LOG_LINE = 65536
RESERVED_JVM = ("-Ddatax.home=", "-Dlogback.configurationFile=", "-Djava.class.path=", "-Dfile.encoding=")


class DataXRunner:
    def __init__(
        self,
        *,
        datax_home: str,
        java_bin: str = "java",
        jvm_options: list[str] | None = None,
        env: dict[str, str] | None = None,
        work_dir: str | None = None,
        timeout_seconds: float | None = None,
        terminate_grace_seconds: float = 5,
        log_line: Callable[[str], None] | None = None,
        redactor: SecretRedactor | None = None,
    ) -> None:
        self.datax_home = Path(datax_home)
        self.java_bin = java_bin
        self.jvm_options = list(jvm_options) if jvm_options is not None else ["-Xms512m", "-Xmx1g"]
        self.env = dict(env or {})
        self.work_dir = work_dir
        self.timeout_seconds = timeout_seconds
        self.terminate_grace_seconds = terminate_grace_seconds
        self.log_line = log_line or (lambda _line: None)
        self.redactor = redactor or SecretRedactor()
        self.process: subprocess.Popen | None = None
        self._cancelled = threading.Event()
        self._stop_reader = threading.Event()
        self._lock = threading.RLock()
        self._stopped = False

    def validate_environment(self, job: dict) -> None:
        if os.name != "posix":
            raise DataXEnvironmentError("DataXRunner targets Linux; use WSL for Windows development")
        if not self.datax_home.is_absolute():
            raise DataXEnvironmentError("datax_home must be an absolute path")
        if not (self.datax_home / "conf" / "core.json").is_file():
            raise DataXEnvironmentError(
                "DataX conf/core.json is missing; a compiled DataX distribution is required"
            )
        if not any((self.datax_home / "lib").glob("*.jar")):
            raise DataXEnvironmentError("DataX lib/*.jar is missing; source code alone is not a runtime")
        executable = shutil.which(self.java_bin)
        if executable is None:
            raise DataXEnvironmentError("java_bin does not identify an executable")
        self.java_bin = executable
        if not isinstance(self.jvm_options, list) or not all(isinstance(v, str) for v in self.jvm_options):
            raise DataXConfigError("jvm_options must be a list of JVM argument strings")
        for option in self.jvm_options:
            if (
                not option.startswith("-")
                or option in {"-cp", "-classpath", "--class-path", "-jar"}
                or option.startswith(RESERVED_JVM)
            ):
                raise DataXConfigError("jvm_options contains a reserved launcher argument")
        if not all(
            isinstance(k, str) and isinstance(v, str) and "=" not in k and "\x00" not in k + v
            for k, v in self.env.items()
        ):
            raise DataXConfigError("env must contain valid string environment keys and values")
        if self.timeout_seconds is not None and (
            isinstance(self.timeout_seconds, bool) or self.timeout_seconds <= 0
        ):
            raise DataXConfigError("timeout_seconds must be positive")
        if not 0 <= self.terminate_grace_seconds <= 30:
            raise DataXConfigError("terminate_grace_seconds must be between 0 and 30")
        if self.work_dir is not None and not Path(self.work_dir).is_dir():
            raise DataXEnvironmentError("work_dir must name an existing writable directory")
        for role in ("reader", "writer"):
            name = job["job"]["content"][0][role]["name"]
            if not isinstance(name, str) or not PLUGIN_NAME.fullmatch(name):
                raise DataXConfigError("Invalid DataX plugin name")
            matches = []
            for metadata_path in (self.datax_home / "plugin" / role).glob("*/plugin.json"):
                try:
                    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
                except (ValueError, OSError) as exc:
                    raise DataXEnvironmentError("DataX plugin.json cannot be read as JSON") from exc
                if metadata.get("name") == name:
                    matches.append(metadata_path.parent)
            if len(matches) != 1 or not any(matches[0].rglob("*.jar")):
                raise DataXEnvironmentError(f"Compiled DataX {role} plugin {name} is missing")
        self._validate_rate_limits(job)

    def _validate_rate_limits(self, job: dict) -> None:
        try:
            base = json.loads((self.datax_home / "conf" / "core.json").read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            raise DataXEnvironmentError("DataX conf/core.json cannot be read as JSON") from exc
        defaults = base.get("core", {}).get("transport", {}).get("channel", {}).get("speed", {})
        overrides = job.get("core", {}).get("transport", {}).get("channel", {}).get("speed", {})
        for field in ("byte", "record"):
            if job["job"]["setting"]["speed"].get(field, 0) > 0:
                limit = overrides.get(field, defaults.get(field))
                if type(limit) is not int or limit <= 0:
                    raise DataXConfigError(
                        f"speed.{field} requires a positive per-channel core speed.{field}"
                    )

    def build_command(self, job_path: Path, logback_path: Path) -> list[str]:
        return [
            self.java_bin,
            "-server",
            *self.jvm_options,
            "-Dfile.encoding=UTF-8",
            "-Djava.security.egd=file:///dev/urandom",
            f"-Ddatax.home={self.datax_home}",
            f"-Dlogback.configurationFile={logback_path}",
            "-classpath",
            str(self.datax_home / "lib" / "*") + os.pathsep + ".",
            "com.alibaba.datax.core.Engine",
            "-mode",
            "standalone",
            "-jobid",
            str(int.from_bytes(uuid.uuid4().bytes[:7], "big")),
            "-job",
            str(job_path),
        ]

    @staticmethod
    def _private_file(path: Path, content: str) -> None:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)

    def _read_output(self, output: queue.Queue) -> None:
        assert self.process is not None and self.process.stdout is not None
        stream = self.process.stdout
        try:
            while not self._stop_reader.is_set():
                data = stream.readline(MAX_LOG_LINE + 1)
                if not data:
                    break
                if len(data) > MAX_LOG_LINE:
                    while data and not data.endswith(b"\n"):
                        data = stream.readline(MAX_LOG_LINE + 1)
                    line = "[DataX log line omitted: exceeds 64 KiB]"
                else:
                    line = data.decode("utf-8", errors="replace").rstrip("\r\n")
                while not self._stop_reader.is_set():
                    try:
                        output.put(line, timeout=0.1)
                        break
                    except queue.Full:
                        continue
        except (OSError, ValueError):
            pass  # The cancellation path closes the pipe.
        finally:
            while not self._stop_reader.is_set():
                try:
                    output.put(None, timeout=0.1)
                    break
                except queue.Full:
                    continue

    def run(self, job: dict) -> dict:
        # Serialize before creating any files. No passwords appear in command arguments.
        content = ensure_json(job)
        self.redactor.collect(job)
        self.redactor.collect(self.env)
        self.validate_environment(job)
        started = time.monotonic()
        tail: deque[str] = deque(maxlen=20)
        records_read: int | None = None
        records_failed: int | None = None
        output: queue.Queue = queue.Queue(maxsize=256)
        reader_thread: threading.Thread | None = None
        with tempfile.TemporaryDirectory(prefix="datax-", dir=self.work_dir) as folder:
            directory = Path(folder)
            os.chmod(directory, 0o700)
            job_path = directory / "job.json"
            logback_path = directory / "logback.xml"
            self._private_file(job_path, content)
            self._private_file(logback_path, CONSOLE_LOGBACK)
            try:
                with self._lock:
                    if self._cancelled.is_set():
                        raise DataXCancelledError("DataX was cancelled before startup")
                    self.process = subprocess.Popen(
                        self.build_command(job_path, logback_path),
                        cwd=directory,
                        env={**os.environ, **self.env},
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        start_new_session=True,
                        shell=False,
                    )
                reader_thread = threading.Thread(target=self._read_output, args=(output,), daemon=True)
                reader_thread.start()
                ended = False
                while not ended or self.process.poll() is None:
                    if self._cancelled.is_set():
                        raise DataXCancelledError("DataX was cancelled")
                    if self.timeout_seconds is not None and time.monotonic() - started > self.timeout_seconds:
                        raise DataXTimeoutError("DataX process timeout exceeded")
                    try:
                        line = output.get(timeout=0.1)
                    except queue.Empty:
                        continue
                    if line is None:
                        ended = True
                        continue
                    safe_line = self.redactor.text(line)
                    tail.append(safe_line)
                    self.log_line(safe_line)
                    match = re.search(
                        r"(?:读出记录总数|Total\s+records\s+read)\s*[:：]\s*([\d,]+)", line, re.I
                    )
                    if match:
                        records_read = int(match.group(1).replace(",", ""))
                    match = re.search(
                        r"(?:读写失败总数|Total\s+records\s+failed)\s*[:：]\s*([\d,]+)", line, re.I
                    )
                    if match:
                        records_failed = int(match.group(1).replace(",", ""))
                return_code = self.process.wait()
                if self._cancelled.is_set():
                    raise DataXCancelledError("DataX was cancelled")
                if return_code:
                    raise DataXExecutionError(
                        f"DataX exited with code {return_code}. Log tail:\n" + "\n".join(tail)
                    )
                return {
                    "status": "success",
                    "return_code": return_code,
                    "duration_seconds": round(time.monotonic() - started, 3),
                    "records_read": records_read,
                    "records_failed": records_failed,
                    "reader_plugin": job["job"]["content"][0]["reader"]["name"],
                    "writer_plugin": job["job"]["content"][0]["writer"]["name"],
                }
            finally:
                self._stop_reader.set()
                self._stop_process()
                if reader_thread is not None:
                    reader_thread.join(timeout=2)
                if self.process is not None and self.process.stdout is not None:
                    self.process.stdout.close()

    def terminate(self) -> None:
        self._cancelled.set()
        self._stop_reader.set()
        self._stop_process()

    def request_terminate(self) -> None:
        """Signal-handler callback: defer wait/kill escalation to run()'s cleanup."""
        self._cancelled.set()
        self._stop_reader.set()
        if self.process is not None:
            try:
                os.killpg(self.process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass

    def _stop_process(self) -> None:
        with self._lock:
            if self.process is None or self._stopped:
                return
            process = self.process
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                self._stopped = True
                process.wait()
                return
            deadline = time.monotonic() + self.terminate_grace_seconds
            while time.monotonic() < deadline:
                process.poll()
                try:
                    os.killpg(process.pid, 0)
                except ProcessLookupError:
                    break
                time.sleep(0.05)
            else:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            process.wait()
            self._stopped = True
