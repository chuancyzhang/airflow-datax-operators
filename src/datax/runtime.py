"""Resolve platform paths at task execution time, never during DAG parsing."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from airflow.sdk import Variable

from datax.exceptions import DataXConfigError


@dataclass(frozen=True)
class DataXRuntime:
    datax_home: str
    java_bin: str


def resolve_runtime(*, datax_home: str | None = None, java_bin: str | None = None) -> DataXRuntime:
    """Explicit operator values override shared Airflow Variables and defaults."""
    if datax_home is None:
        datax_home = Variable.get("datax_home", default="/opt/datax")
    if java_bin is None:
        java_home = os.environ.get("JAVA_HOME")
        java_default = str(Path(java_home) / "bin" / "java") if java_home else "java"
        java_bin = Variable.get("datax_java_bin", default=java_default)
    for name, value in (("datax_home", datax_home), ("datax_java_bin", java_bin)):
        if not isinstance(value, str) or not value.strip():
            raise DataXConfigError(f"{name} must be a nonempty string")
    return DataXRuntime(datax_home=datax_home, java_bin=java_bin)
