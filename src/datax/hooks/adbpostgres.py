"""DataX adbpostgres adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class AdbPostgresDataXHook(NativeDataXHook):
    hook_name = "adbpg"
    writer_plugin = "adbpgwriter"
    required_writer = ("username", "password", "host", "port", "database", "schema", "table", "column")
    connection_fields = {
        "username": "login",
        "password": "password",
        "host": "host",
        "port": "port",
        "database": "schema",
    }

    @classmethod
    def normalize(cls, role: str, parameters: dict) -> dict:
        parameters.setdefault("column", ["*"])
        return parameters


__all__ = ["AdbPostgresDataXHook"]
