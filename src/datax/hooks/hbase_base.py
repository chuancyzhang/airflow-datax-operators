"""DataX hbase base adapter."""

from __future__ import annotations

from datax.config import choice, nonempty_list, require
from datax.exceptions import DataXConfigError
from datax.hooks.base import BaseDataXHook


class HBaseDataXHook(BaseDataXHook):
    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "hbaseConfig", "table", "mode")
        if not isinstance(parameters["hbaseConfig"], dict):
            raise DataXConfigError("hbaseConfig must be a dictionary")
        nonempty_list(parameters, "column")
        if role == "reader":
            choice(
                parameters,
                "mode",
                ("normal", "multiVersionFixedColumn"),
                required=True,
            )
            if parameters["mode"] == "multiVersionFixedColumn":
                require(parameters, "maxVersion")
        else:
            choice(
                parameters,
                "mode",
                ("normal",),
                required=True,
            )
            nonempty_list(parameters, "rowkeyColumn")


__all__ = ["HBaseDataXHook"]
