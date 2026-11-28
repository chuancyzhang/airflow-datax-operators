"""DataX stream adapter."""

from __future__ import annotations

from datax.config import is_template, nonempty_list, require
from datax.exceptions import DataXConfigError
from datax.hooks.base import BaseDataXHook, register_hook


@register_hook
class StreamDataXHook(BaseDataXHook):
    hook_name = "stream"
    reader_plugin = "streamreader"
    writer_plugin = "streamwriter"

    @classmethod
    def normalize(cls, role: str, parameters: dict) -> dict:
        if role == "writer":
            parameters.setdefault("print", False)
        return parameters

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        if role == "reader":
            nonempty_list(parameters, "column")
            for column in parameters["column"]:
                if not isinstance(column, dict):
                    raise DataXConfigError("Stream columns must be typed dictionaries")
                require(column, "type")
            require(parameters, "sliceRecordCount")
            count = parameters["sliceRecordCount"]
            if not is_template(count) and (type(count) is not int or count < 0):
                raise DataXConfigError("sliceRecordCount must be a nonnegative integer per channel")
        elif type(parameters.get("print")) is not bool:
            raise DataXConfigError("Stream Writer print must be a boolean")


__all__ = ["StreamDataXHook"]
