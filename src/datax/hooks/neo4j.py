"""DataX neo4j adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class Neo4jDataXHook(NativeDataXHook):
    hook_name = "neo4j"
    writer_plugin = "neo4jWriter"
    required_writer = ("uri", "database", "cypher", "properties")
    list_fields = ("properties",)
    connection_fields = {"username": "login", "password": "password", "uri": "extra.uri"}


__all__ = ["Neo4jDataXHook"]
