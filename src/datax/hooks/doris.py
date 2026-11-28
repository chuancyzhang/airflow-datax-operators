"""DataX doris adapter."""

from __future__ import annotations

from datax.config import nonempty_list, require
from datax.exceptions import DataXConfigError
from datax.hooks.base import register_hook
from datax.hooks.jdbc_base import JdbcDataXHook


@register_hook
class DorisDataXHook(JdbcDataXHook):
    hook_name = "doris"
    reader_plugin = "dorisreader"
    writer_plugin = "doriswriter"

    @classmethod
    def normalize(cls, role: str, parameters: dict) -> dict:
        database = parameters.pop("selected_database", None)
        parameters = super().normalize(role, parameters)
        if database is not None:
            group = parameters["connection"][0]
            if "selectedDatabase" in group:
                raise DataXConfigError("Duplicate selectedDatabase")
            group["selectedDatabase"] = database
        return parameters

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        super().validate(role, parameters)
        if role == "writer":
            nonempty_list(parameters, "loadUrl")
            for group in parameters["connection"]:
                require(group, "selectedDatabase")


__all__ = ["DorisDataXHook"]
