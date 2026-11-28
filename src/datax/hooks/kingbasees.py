"""DataX kingbasees adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class KingbaseESDataXHook(JdbcDataXHook):
    hook_name = "kingbasees"
    reader_plugin = "kingbaseesreader"
    writer_plugin = "kingbaseeswriter"
    unsupported_writer = ("writeMode",)


__all__ = ["KingbaseESDataXHook"]
