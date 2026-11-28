"""DataX mongodb adapter."""

from __future__ import annotations

from datax.config import nonempty_list, require, string_list
from datax.exceptions import DataXConfigError
from datax.hooks.base import BaseDataXHook, register_hook
from datax.hooks.file_base import typed_columns


@register_hook
class MongoDBDataXHook(BaseDataXHook):
    hook_name = "mongodb"
    reader_plugin = "mongodbreader"
    writer_plugin = "mongodbwriter"
    connection_fields = {"userName": "login", "userPassword": "password", "dbName": "schema"}

    @classmethod
    def normalize(cls, role: str, parameters: dict) -> dict:
        if "address" in parameters:
            parameters["address"] = string_list(parameters["address"], "address")
        return parameters

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "dbName", "collectionName")
        nonempty_list(parameters, "address")
        typed_columns(parameters, names=True)
        if role == "writer" and "upsertInfo" in parameters:
            upsert = parameters["upsertInfo"]
            if not isinstance(upsert, dict) or type(upsert.get("isUpsert")) is not bool:
                raise DataXConfigError("upsertInfo.isUpsert must be a boolean")
            if upsert["isUpsert"]:
                require(upsert, "upsertKey")


__all__ = ["MongoDBDataXHook"]
