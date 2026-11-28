"""DataX cassandra adapter."""

from __future__ import annotations

from datax.hooks.base import register_hook
from datax.hooks.native_base import NativeDataXHook


@register_hook
class CassandraDataXHook(NativeDataXHook):
    hook_name = "cassandra"
    reader_plugin = "cassandrareader"
    writer_plugin = "cassandrawriter"
    required_reader = ("host", "keyspace", "table", "column")
    required_writer = required_reader
    connection_fields = {"host": "host", "port": "port", "username": "login", "password": "password"}


__all__ = ["CassandraDataXHook"]
