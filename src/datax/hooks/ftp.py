"""DataX ftp adapter."""

from __future__ import annotations

from typing import Any

from datax.config import choice, require
from datax.exceptions import DataXConfigError
from datax.hooks.base import register_hook
from datax.hooks.txtfile import TxtFileDataXHook


@register_hook
class FtpDataXHook(TxtFileDataXHook):
    hook_name = "ftp"
    reader_plugin = "ftpreader"
    writer_plugin = "ftpwriter"
    connection_fields = {
        "host": "host",
        "port": "port",
        "username": "login",
        "password": "password",
        "protocol": "extra.protocol",
    }

    def inject_connection(
        self, parameters: dict, conn_id: str, connection: Any, resolve_connections: bool, *, role: str
    ) -> None:
        super().inject_connection(parameters, conn_id, connection, resolve_connections, role=role)
        if resolve_connections and "protocol" not in parameters and connection.conn_type in {"ftp", "sftp"}:
            parameters["protocol"] = connection.conn_type

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        super().validate(role, parameters)
        require(parameters, "host", "username", "protocol")
        if "password" not in parameters:
            raise DataXConfigError("FTP/SFTP password is required by the official plugin")
        choice(parameters, "protocol", ("ftp", "sftp"), required=True)


__all__ = ["FtpDataXHook"]
