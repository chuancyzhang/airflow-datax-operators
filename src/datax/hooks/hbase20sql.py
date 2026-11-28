"""DataX hbase20sql adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class HBase20SqlDataXHook(NativeDataXHook):
    hook_name = "hbase20xsql"
    reader_plugin = "hbase20xsqlreader"
    writer_plugin = "hbase20xsqlwriter"
    required_reader = ("queryServerAddress", "table", "column")
    required_writer = required_reader


__all__ = ["HBase20SqlDataXHook"]
