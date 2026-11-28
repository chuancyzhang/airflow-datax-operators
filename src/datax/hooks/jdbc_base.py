"""DataX jdbc base adapter."""

from __future__ import annotations

from typing import Any, ClassVar
from urllib.parse import quote

from datax.config import choice, is_template, nonempty_list, require, string_list
from datax.exceptions import DataXConfigError
from datax.hooks.base import BaseDataXHook


class JdbcDataXHook(BaseDataXHook):
    connection_fields = {"username": "login", "password": "password"}
    jdbc_scheme: ClassVar[str | None] = None
    default_port: ClassVar[int | None] = None
    unsupported_reader: ClassVar[tuple[str, ...]] = ()
    unsupported_writer: ClassVar[tuple[str, ...]] = ()
    writer_modes: ClassVar[tuple[str, ...]] = ()
    auto_column_roles: ClassVar[tuple[str, ...]] = ("reader", "writer")

    @classmethod
    def normalize(cls, role: str, parameters: dict) -> dict:
        connection_fields = {key for key in ("table", "jdbcUrl", "querySql") if key in parameters}
        if "connection" in parameters and connection_fields:
            raise DataXConfigError("Use either native connection or table/jdbc_url/query_sql arguments")
        if "connection" not in parameters:
            connection = {}
            for key in connection_fields:
                value = parameters.pop(key)
                if key in {"table", "querySql"} or role == "reader":
                    value = string_list(value, key)
                connection[key] = value
            parameters["connection"] = [connection]
        groups = parameters.get("connection")
        table_mode = role == "writer" or (
            isinstance(groups, list) and groups and all(isinstance(g, dict) and "table" in g for g in groups)
        )
        if "column" not in parameters and table_mode:
            if role not in cls.auto_column_roles:
                raise DataXConfigError(
                    f"{cls.__name__} {role} requires explicit columns in this plugin version"
                )
            # DataX performs table expansion / SELECT * using its existing JDBC plugins.
            # No Python database driver or parse-time schema query is needed.
            parameters["column"] = ["*"]
        return parameters

    def _jdbc_url(self, connection: Any) -> str | None:
        extra = connection.extra_dejson
        explicit = extra.get("jdbc_url", extra.get("jdbcUrl"))
        if explicit is not None:
            if not isinstance(explicit, str) or not explicit.startswith("jdbc:"):
                raise DataXConfigError("Connection extra.jdbc_url must be a JDBC URL string")
            return explicit
        host = connection.host
        if not host:
            return None
        host = f"[{host}]" if ":" in host and not host.startswith("[") else host
        port = connection.port or self.default_port
        schema = connection.schema
        if self.jdbc_scheme in {"mysql", "postgresql"} and schema:
            return f"jdbc:{self.jdbc_scheme}://{host}:{port}/{quote(schema, safe='')}"
        if self.jdbc_scheme == "sqlserver" and schema:
            if any(character in schema for character in ";{}"):
                raise DataXConfigError(
                    "Use an explicit JDBC URL for a SQL Server database with special characters"
                )
            return f"jdbc:sqlserver://{host}:{port};databaseName={schema}"
        if self.jdbc_scheme == "oracle":
            if extra.get("service_name"):
                return f"jdbc:oracle:thin:@//{host}:{port}/{extra['service_name']}"
            if extra.get("sid"):
                return f"jdbc:oracle:thin:@{host}:{port}:{extra['sid']}"
        return None

    def inject_connection(
        self, parameters: dict, conn_id: str, connection: Any, resolve_connections: bool, *, role: str
    ) -> None:
        super().inject_connection(parameters, conn_id, connection, resolve_connections, role=role)
        groups = parameters.get("connection")
        if not isinstance(groups, list):
            return  # The schema validator produces a field-specific error.
        for group in groups:
            if not isinstance(group, dict) or "jdbcUrl" in group:
                continue
            url = self._jdbc_url(connection) if resolve_connections else f"<connection:{conn_id}.jdbc_url>"
            if url is not None:
                # Reader URLs are arrays; writer URLs are strings in the official schema.
                group["jdbcUrl"] = [url] if role == "reader" else url

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        require(parameters, "username", "connection")
        if "password" not in parameters or not isinstance(parameters["password"], str):
            raise DataXConfigError("JDBC password must be present (an empty password is allowed)")
        if not isinstance(parameters["username"], str):
            raise DataXConfigError("JDBC username must be a string")
        unsupported = cls.unsupported_reader if role == "reader" else cls.unsupported_writer
        for field in unsupported:
            if field in parameters:
                raise DataXConfigError(f"{cls.__name__} {role} does not support {field}")
        groups = parameters["connection"]
        if not isinstance(groups, list) or not groups or not all(isinstance(g, dict) for g in groups):
            raise DataXConfigError("JDBC connection must be a nonempty list of dictionaries")
        has_table = False
        has_query = False
        for group in groups:
            require(group, "jdbcUrl")
            if role == "reader":
                if not isinstance(group["jdbcUrl"], list):
                    raise DataXConfigError("Reader connection.jdbcUrl must be a list")
                string_list(group["jdbcUrl"], "connection.jdbcUrl")
                if ("table" in group) == ("querySql" in group):
                    raise DataXConfigError(
                        "Each JDBC reader connection needs exactly one of table or querySql"
                    )
                field = "querySql" if "querySql" in group else "table"
                if not isinstance(group[field], list):
                    raise DataXConfigError(f"connection.{field} must be a list")
                string_list(group[field], field)
                has_table |= field == "table"
                has_query |= field == "querySql"
            else:
                if not isinstance(group["jdbcUrl"], str):
                    raise DataXConfigError("Writer connection.jdbcUrl must be a string")
                nonempty_list(group, "table")
                string_list(group["table"], "connection.table")
        if has_table and has_query:
            raise DataXConfigError("Do not mix table and querySql modes in one reader")
        if role == "reader" and has_query:
            for field in ("column", "where", "splitPk"):
                if field in parameters:
                    raise DataXConfigError(f"querySql mode must not include ignored parameter {field}")
        else:
            nonempty_list(parameters, "column")
            string_list(parameters["column"], "column")
        if role == "writer" and cls.writer_modes:
            choice(parameters, "writeMode", cls.writer_modes)
        for field in ("fetchSize", "batchSize"):
            if field in parameters and not is_template(parameters[field]):
                if type(parameters[field]) is not int or parameters[field] <= 0:
                    raise DataXConfigError(f"{field} must be a positive integer")


__all__ = ["JdbcDataXHook"]
