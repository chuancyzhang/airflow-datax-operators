"""DataX opentsdb adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class OpenTSDBDataXHook(NativeDataXHook):
    hook_name = "opentsdb"
    reader_plugin = "opentsdbreader"
    required_reader = ("endpoint", "column", "beginDateTime", "endDateTime")


__all__ = ["OpenTSDBDataXHook"]
