"""DataX hbase11sql adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class HBase11SqlDataXHook(NativeDataXHook):
    hook_name = "hbase11xsql"
    reader_plugin = "hbase11xsqlreader"
    required_reader = ("hbaseConfig", "table", "column")


__all__ = ["HBase11SqlDataXHook"]
