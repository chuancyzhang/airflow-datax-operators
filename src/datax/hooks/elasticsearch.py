"""DataX elasticsearch adapter."""

from __future__ import annotations

from datax.config import require
from datax.hooks.base import BaseDataXHook, register_hook
from datax.hooks.file_base import typed_columns


@register_hook
class ElasticsearchDataXHook(BaseDataXHook):
    hook_name = "elasticsearch"
    writer_plugin = "elasticsearchwriter"
    connection_fields = {"endpoint": "extra.endpoint", "accessId": "login", "accessKey": "password"}

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "endpoint", "index")
        typed_columns(parameters, names=True)


__all__ = ["ElasticsearchDataXHook"]
