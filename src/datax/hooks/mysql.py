"""DataX mysql adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class MySQLDataXHook(JdbcDataXHook):
    hook_name = "mysql"
    reader_plugin = "mysqlreader"
    writer_plugin = "mysqlwriter"
    jdbc_scheme = "mysql"
    default_port = 3306
    unsupported_reader = ("fetchSize", "writeMode")
    writer_modes = ("insert", "replace", "update")


__all__ = ["MySQLDataXHook"]
