"""DataX gaussdb adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class GaussDBDataXHook(JdbcDataXHook):
    hook_name = "gaussdb"
    reader_plugin = "gaussdbreader"
    writer_plugin = "gaussdbwriter"
    unsupported_writer = ("writeMode",)


__all__ = ["GaussDBDataXHook"]
