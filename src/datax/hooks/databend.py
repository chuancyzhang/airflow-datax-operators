"""DataX databend adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class DatabendDataXHook(JdbcDataXHook):
    hook_name = "databend"
    writer_plugin = "databendwriter"


__all__ = ["DatabendDataXHook"]
