"""DataX txtfile adapter."""

from __future__ import annotations

from datax.config import require, string_list
from datax.exceptions import DataXConfigError
from datax.hooks.base import BaseDataXHook, register_hook
from datax.hooks.file_base import delimiter, file_write_mode, typed_columns


@register_hook
class TxtFileDataXHook(BaseDataXHook):
    hook_name = "txtfile"
    reader_plugin = "txtfilereader"
    writer_plugin = "txtfilewriter"

    @classmethod
    def normalize(cls, role: str, parameters: dict) -> dict:
        if role == "reader" and "path" in parameters:
            parameters["path"] = string_list(parameters["path"], "path")
        return parameters

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "path")
        if role == "reader":
            if not isinstance(parameters["path"], list):
                raise DataXConfigError("Text reader path must be a list")
            string_list(parameters["path"], "path")
            typed_columns(parameters, allow_star=True)
            delimiter(parameters, required=True)
        else:
            require(parameters, "fileName")
            if not isinstance(parameters["path"], str):
                raise DataXConfigError("Text writer path must be a string")
            file_write_mode(parameters)
            delimiter(parameters)


__all__ = ["TxtFileDataXHook"]
