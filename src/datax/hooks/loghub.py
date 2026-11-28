"""DataX loghub adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class LogHubDataXHook(NativeDataXHook):
    hook_name = "loghub"
    reader_plugin = "loghubreader"
    writer_plugin = "loghubwriter"
    required_reader = ("endpoint", "accessId", "accessKey", "project", "logstore", "column")
    required_writer = required_reader
    connection_fields = {"accessId": "login", "accessKey": "password", "endpoint": "extra.endpoint"}


__all__ = ["LogHubDataXHook"]
