"""DataX hbase094 adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.hbase_base import HBaseDataXHook


@register_hook
class HBase094DataXHook(HBaseDataXHook):
    hook_name = "hbase094x"
    reader_plugin = "hbase094xreader"
    writer_plugin = "hbase094xwriter"


__all__ = ["HBase094DataXHook"]
