"""DataX kudu adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class KuduDataXHook(NativeDataXHook):
    hook_name = "kudu"
    writer_plugin = "kuduwriter"
    required_writer = ("kuduConfig", "table", "column")


__all__ = ["KuduDataXHook"]
