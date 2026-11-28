"""DataX clickhouse adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class ClickHouseDataXHook(JdbcDataXHook):
    hook_name = "clickhouse"
    reader_plugin = "clickhousereader"
    writer_plugin = "clickhousewriter"


__all__ = ["ClickHouseDataXHook"]
