"""DataX postgres adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class PostgresDataXHook(JdbcDataXHook):
    hook_name = "postgresql"
    reader_plugin = "postgresqlreader"
    writer_plugin = "postgresqlwriter"
    jdbc_scheme = "postgresql"
    default_port = 5432
    unsupported_writer = ("writeMode",)


__all__ = ["PostgresDataXHook"]
