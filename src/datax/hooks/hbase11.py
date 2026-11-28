"""DataX hbase11 adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.hbase_base import HBaseDataXHook


@register_hook
class HBase11DataXHook(HBaseDataXHook):
    hook_name = "hbase11x"
    reader_plugin = "hbase11xreader"
    writer_plugin = "hbase11xwriter"


__all__ = ["HBase11DataXHook"]
