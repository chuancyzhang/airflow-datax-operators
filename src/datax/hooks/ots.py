"""DataX ots adapter."""

from __future__ import annotations

from datax.config import choice, nonempty_list, require
from datax.hooks.access_key_base import AccessKeyDataXHook
from datax.hooks.base import register_hook


@register_hook
class OtsDataXHook(AccessKeyDataXHook):
    hook_name = "ots"
    reader_plugin = "otsreader"
    writer_plugin = "otswriter"

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "endpoint", "accessId", "accessKey", "instanceName", "table")
        nonempty_list(parameters, "column")
        if role == "writer":
            nonempty_list(parameters, "primaryKey")
            choice(parameters, "writeMode", ("PutRow", "UpdateRow"), required=True)


__all__ = ["OtsDataXHook"]
