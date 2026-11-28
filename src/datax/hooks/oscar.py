"""DataX oscar adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class OscarDataXHook(JdbcDataXHook):
    hook_name = "oscar"
    writer_plugin = "oscarwriter"
    unsupported_writer = ("writeMode",)


__all__ = ["OscarDataXHook"]
