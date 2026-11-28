"""DataX gdb adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class GdbDataXHook(NativeDataXHook):
    hook_name = "gdb"
    reader_plugin = "gdbreader"
    writer_plugin = "gdbwriter"
    required_reader = ("host", "port", "username", "password", "labelType", "column")
    required_writer = required_reader + ("label",)
    connection_fields = {"host": "host", "port": "port", "username": "login", "password": "password"}


__all__ = ["GdbDataXHook"]
