"""DataX oss adapter."""

from __future__ import annotations

from datax.config import nonempty_list, require, string_list
from datax.exceptions import DataXConfigError
from datax.hooks.access_key_base import AccessKeyDataXHook
from datax.hooks.base import register_hook
from datax.hooks.file_base import delimiter, file_write_mode, typed_columns


@register_hook
class OssDataXHook(AccessKeyDataXHook):
    hook_name = "oss"
    reader_plugin = "ossreader"
    writer_plugin = "osswriter"

    @classmethod
    def normalize(cls, role: str, parameters: dict) -> dict:
        if role == "reader" and "object" in parameters:
            parameters["object"] = string_list(parameters["object"], "object")
        return parameters

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "endpoint", "accessId", "accessKey", "bucket", "object")
        if role == "reader":
            nonempty_list(parameters, "object")
            typed_columns(parameters, allow_star=True)
            delimiter(parameters, required=True)
        else:
            if not isinstance(parameters["object"], str):
                raise DataXConfigError("OSS Writer object must be a string prefix")
            file_write_mode(parameters)
            delimiter(parameters)


__all__ = ["OssDataXHook"]
