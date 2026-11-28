"""DataX milvus adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class MilvusDataXHook(NativeDataXHook):
    hook_name = "milvus"
    writer_plugin = "milvuswriter"
    required_writer = ("endpoint", "collection", "column")
    connection_fields = {"username": "login", "password": "password", "endpoint": "extra.endpoint"}


__all__ = ["MilvusDataXHook"]
