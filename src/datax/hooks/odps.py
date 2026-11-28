"""DataX odps adapter."""

from __future__ import annotations

from datax.config import choice, nonempty_list, require, string_list
from datax.exceptions import DataXConfigError
from datax.hooks.access_key_base import AccessKeyDataXHook
from datax.hooks.base import register_hook


@register_hook
class OdpsDataXHook(AccessKeyDataXHook):
    hook_name = "odps"
    reader_plugin = "odpsreader"
    writer_plugin = "odpswriter"
    connection_fields = {
        "accessId": "login",
        "accessKey": "password",
        "project": "schema",
        "odpsServer": "extra.odps_server",
        "tunnelServer": "extra.tunnel_server",
    }

    @classmethod
    def normalize(cls, role: str, parameters: dict) -> dict:
        if role == "reader" and "partition" in parameters:
            parameters["partition"] = string_list(parameters["partition"], "partition")
        return parameters

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "accessId", "accessKey", "project", "table", "odpsServer", "tunnelServer")
        if role == "reader":
            nonempty_list(parameters, "column")
            if "partition" in parameters and not isinstance(parameters["partition"], list):
                raise DataXConfigError("ODPS Reader partition must be a list")
            choice(parameters, "splitMode", ("record", "partition"))
        else:
            if "truncate" not in parameters or type(parameters["truncate"]) is not bool:
                raise DataXConfigError("ODPS Writer requires an explicit boolean truncate")
            if "partition" in parameters and not isinstance(parameters["partition"], str):
                raise DataXConfigError("ODPS Writer partition must be a string")


__all__ = ["OdpsDataXHook"]
