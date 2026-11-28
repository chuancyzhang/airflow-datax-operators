"""DataX drds adapter."""

from __future__ import annotations

from datax.exceptions import DataXConfigError
from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class DrdsDataXHook(JdbcDataXHook):
    hook_name = "drds"
    reader_plugin = "drdsreader"
    writer_plugin = "drdswriter"
    jdbc_scheme = "mysql"
    default_port = 3306
    unsupported_reader = ("splitPk", "fetchSize")
    writer_modes = ("replace", "insert ignore")

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        super().validate(role, parameters)
        if len(parameters["connection"]) != 1:
            raise DataXConfigError("DRDS supports exactly one connection")
        group = parameters["connection"][0]
        if role == "reader" and len(group["jdbcUrl"]) != 1:
            raise DataXConfigError("DRDS Reader supports exactly one JDBC URL")
        for field in ("table", "querySql"):
            if field in group and len(group[field]) != 1:
                raise DataXConfigError(f"DRDS supports exactly one {field}")


__all__ = ["DrdsDataXHook"]
