"""DataX sybase adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class SybaseDataXHook(JdbcDataXHook):
    hook_name = "sybase"
    reader_plugin = "sybasereader"


__all__ = ["SybaseDataXHook"]
