"""DataX tdengine adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class TDengineDataXHook(JdbcDataXHook):
    hook_name = "tdengine"
    reader_plugin = "tdenginereader"
    writer_plugin = "tdenginewriter"
    auto_column_roles = ("reader",)


__all__ = ["TDengineDataXHook"]
