"""DataX starrocks adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.doris import DorisDataXHook


@register_hook
class StarRocksDataXHook(DorisDataXHook):
    hook_name = "starrocks"
    reader_plugin = None
    writer_plugin = "starrockswriter"


__all__ = ["StarRocksDataXHook"]
