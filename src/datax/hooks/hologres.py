"""DataX hologres adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class HologresDataXHook(JdbcDataXHook):
    # BaseWriter.java / OriginalConfPretreatmentUtil require connection[].jdbcUrl,
    # despite the stale flat url/database template.
    hook_name = "hologresjdbc"
    writer_plugin = "hologresjdbcwriter"
    auto_column_roles = ()


__all__ = ["HologresDataXHook"]
