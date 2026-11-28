"""DataX oracle adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class OracleDataXHook(JdbcDataXHook):
    hook_name = "oracle"
    reader_plugin = "oraclereader"
    writer_plugin = "oraclewriter"
    jdbc_scheme = "oracle"
    default_port = 1521
    unsupported_writer = ("writeMode",)


__all__ = ["OracleDataXHook"]
