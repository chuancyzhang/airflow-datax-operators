"""DataX adbmysql adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class AdbMySQLDataXHook(JdbcDataXHook):
    hook_name = "adbmysql"
    writer_plugin = "adbmysqlwriter"


__all__ = ["AdbMySQLDataXHook"]
