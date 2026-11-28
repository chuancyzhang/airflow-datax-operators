"""DataX obhbase adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class ObHBaseDataXHook(NativeDataXHook):
    # This is OceanBase's HBase compatibility reader, with its own connection[] schema.
    hook_name = "obhbase"
    reader_plugin = "obhbasereader"
    required_reader = ("username", "password", "connection", "column", "mode")
    list_fields = ("connection", "column")
    connection_fields = {"username": "login", "password": "password"}


__all__ = ["ObHBaseDataXHook"]
