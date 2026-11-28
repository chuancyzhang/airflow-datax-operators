"""Airflow 3.3 operator accepting code-defined, independently composable endpoints."""

from __future__ import annotations

from typing import Any

from airflow.exceptions import AirflowException
from airflow.sdk import BaseOperator
from airflow.sdk.exceptions import AirflowFailException

from datax.exceptions import DataXConfigError, DataXEnvironmentError, DataXExecutionError
from datax.job import build_job
from datax.runner import DataXRunner
from datax.runtime import resolve_runtime
from datax.security import SecretRedactor


class DataXOperator(BaseOperator):
    template_fields = (
        "reader",
        "writer",
        "setting",
        "transformer",
        "core",
        "common",
        "datax_home",
        "java_bin",
        "jvm_options",
        "env",
        "work_dir",
    )
    template_fields_renderers = {
        "reader": "json",
        "writer": "json",
        "setting": "json",
        "transformer": "json",
        "core": "json",
        "common": "json",
        "env": "json",
    }
    template_ext: tuple[str, ...] = ()
    ui_color = "#dceef8"
    custom_operator_name = "DataX"

    def __init__(
        self,
        *,
        reader: dict,
        writer: dict,
        datax_home: str | None = None,
        java_bin: str | None = None,
        setting: dict | None = None,
        transformer: list | None = None,
        core: dict | None = None,
        common: dict | None = None,
        jvm_options: list[str] | None = None,
        env: dict[str, str] | None = None,
        work_dir: str | None = None,
        timeout_seconds: float | None = None,
        terminate_grace_seconds: float = 5,
        validate_only: bool = False,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        # Airflow requires direct assignment of templated constructor arguments.
        # In particular, do not instantiate Hooks or read Connections here.
        self.reader = reader
        self.writer = writer
        self.setting = setting
        self.transformer = transformer
        self.core = core
        self.common = common
        self.datax_home = datax_home
        self.java_bin = java_bin
        self.jvm_options = jvm_options
        self.env = env
        self.work_dir = work_dir
        self.timeout_seconds = timeout_seconds
        self.terminate_grace_seconds = terminate_grace_seconds
        self.validate_only = validate_only
        self._runner: DataXRunner | None = None

    def execute(self, context: Any) -> dict:
        redactor = SecretRedactor()
        try:
            job = build_job(
                reader=self.reader,
                writer=self.writer,
                setting=self.setting,
                transformer=self.transformer,
                core=self.core,
                common=self.common,
                resolve_connections=not self.validate_only,
                redactor=redactor,
            )
            if self.validate_only:
                return {
                    "status": "validated",
                    "validation_scope": "static",
                    "connections_resolved": False,
                    "reader_plugin": job["job"]["content"][0]["reader"]["name"],
                    "writer_plugin": job["job"]["content"][0]["writer"]["name"],
                }
            runtime = resolve_runtime(datax_home=self.datax_home, java_bin=self.java_bin)
            self._runner = DataXRunner(
                datax_home=runtime.datax_home,
                java_bin=runtime.java_bin,
                jvm_options=self.jvm_options,
                env=self.env,
                work_dir=self.work_dir,
                timeout_seconds=self.timeout_seconds,
                terminate_grace_seconds=self.terminate_grace_seconds,
                log_line=lambda line: self.log.info("%s", line),
                redactor=redactor,
            )
            return self._runner.run(job)
        except (DataXConfigError, DataXEnvironmentError) as exc:
            raise AirflowFailException(str(exc)) from exc
        except DataXExecutionError as exc:
            raise AirflowException(str(exc)) from exc
        finally:
            if self._runner is not None:
                self._runner.terminate()
                self._runner = None

    def on_kill(self) -> None:
        if self._runner is not None:
            self._runner.request_terminate()
