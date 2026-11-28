"""DataX ads adapter."""

from __future__ import annotations

from datax.config import choice, nonempty_list, require
from datax.exceptions import DataXConfigError
from datax.hooks.base import BaseDataXHook, register_hook


@register_hook
class AdsDataXHook(BaseDataXHook):
    hook_name = "ads"
    writer_plugin = "adswriter"
    connection_fields = {"username": "login", "password": "password", "url": "extra.url"}

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "url", "username", "password", "schema", "table")
        choice(parameters, "writeMode", ("insert", "load"), required=True)
        if parameters["writeMode"] == "insert":
            nonempty_list(parameters, "column")
        else:
            # Load-mode ODPS authentication can be supplied through connection_bindings.
            require(parameters, "odps", "overWrite", "lifeCycle")
            if not isinstance(parameters["odps"], dict):
                raise DataXConfigError("ADS load mode requires an odps configuration dictionary")
            require(parameters["odps"], "accessId", "accessKey", "project", "odpsServer", "tunnelServer")


__all__ = ["AdsDataXHook"]
