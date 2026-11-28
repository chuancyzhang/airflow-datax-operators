"""DataX rdbms adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class RdbmsDataXHook(JdbcDataXHook):
    """Generic JDBC; an explicit JDBC URL and installed driver are required."""

    hook_name = "rdbms"
    reader_plugin = "rdbmsreader"
    writer_plugin = "rdbmswriter"


__all__ = ["RdbmsDataXHook"]
