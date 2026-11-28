"""DataX tsdb adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class TSDBDataXHook(NativeDataXHook):
    hook_name = "tsdb"
    reader_plugin = "tsdbreader"
    writer_plugin = "tsdbwriter"
    required_reader = ("endpoint", "column", "beginDateTime", "endDateTime")
    required_writer = ("endpoint",)


__all__ = ["TSDBDataXHook"]
