"""DataX ocs adapter."""

from __future__ import annotations

from datax.config import choice, require
from datax.exceptions import DataXConfigError
from datax.hooks.base import BaseDataXHook, register_hook


@register_hook
class OcsDataXHook(BaseDataXHook):
    """Current upstream has only ocswriter; its native key is username, not template userName."""

    hook_name = "ocs"
    writer_plugin = "ocswriter"
    connection_fields = {"proxy": "host", "port": "port", "username": "login", "password": "password"}

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "proxy", "username", "password")
        if "userName" in parameters:
            raise DataXConfigError("OCS uses username, as defined in its Key.java")
        choice(parameters, "writeMode", ("set", "add", "replace", "append", "prepend"), required=True)
        choice(parameters, "writeFormat", ("text",))


__all__ = ["OcsDataXHook"]
