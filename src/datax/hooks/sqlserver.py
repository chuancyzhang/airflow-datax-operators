"""DataX sqlserver adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class SQLServerDataXHook(JdbcDataXHook):
    hook_name = "sqlserver"
    reader_plugin = "sqlserverreader"
    writer_plugin = "sqlserverwriter"
    jdbc_scheme = "sqlserver"
    default_port = 1433
    unsupported_writer = ("writeMode",)


__all__ = ["SQLServerDataXHook"]
