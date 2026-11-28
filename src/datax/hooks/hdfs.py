"""DataX hdfs adapter."""

from __future__ import annotations

from datax.config import choice, is_template, require
from datax.exceptions import DataXConfigError
from datax.hooks.base import BaseDataXHook, register_hook
from datax.hooks.file_base import delimiter, file_write_mode, typed_columns


@register_hook
class HdfsDataXHook(BaseDataXHook):
    """Hive storage files use the HDFS plugins; table DDL remains a separate task."""

    hook_name = "hdfs"
    reader_plugin = "hdfsreader"
    writer_plugin = "hdfswriter"
    connection_fields = {"defaultFS": "extra.default_fs"}

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "defaultFS", "path", "fileType", "column")
        file_type = parameters["fileType"]
        if isinstance(file_type, str) and not is_template(file_type):
            parameters["fileType"] = file_type.lower()
        if role == "reader":
            choice(parameters, "fileType", ("text", "orc", "rc", "seq", "csv", "parquet"), required=True)
            typed_columns(parameters, allow_star=True)
            if parameters["fileType"] in {"text", "csv"}:
                delimiter(parameters, required=True)
        else:
            choice(parameters, "fileType", ("text", "orc", "parquet"), required=True)
            require(parameters, "fileName")
            path = parameters["path"]
            if not is_template(path) and (
                not isinstance(path, str) or not path.startswith("/") or "*" in path or "?" in path
            ):
                raise DataXConfigError(
                    "HDFS Writer path must be an absolute path without wildcard characters"
                )
            typed_columns(parameters, names=True)
            file_write_mode(parameters)
            # HdfsWriter.java requires it even for ORC/PARQUET.
            delimiter(parameters, required=True)
        if parameters.get("haveKerberos") in (True, "true"):
            require(parameters, "kerberosKeytabFilePath", "kerberosPrincipal")


__all__ = ["HdfsDataXHook"]
