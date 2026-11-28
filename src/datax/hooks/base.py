"""Hook protocol: factories at parse time; connection resolution at execution time."""

from __future__ import annotations

import copy
from typing import Any, ClassVar

from airflow.sdk import BaseHook

from datax.config import PLUGIN_NAME, json_copy, merge_parameters, pointer_parts, set_pointer
from datax.exceptions import DataXConfigError
from datax.security import SecretRedactor

REGISTRY: dict[str, type[BaseDataXHook]] = {}


def register_hook(cls: type[BaseDataXHook]) -> type[BaseDataXHook]:
    """Custom hooks must be imported in both DAG parsing and worker environments."""
    if not cls.hook_name or cls.hook_name in REGISTRY:
        raise DataXConfigError("DataX hook registration name must be unique")
    REGISTRY[cls.hook_name] = cls
    return cls


class BaseDataXHook(BaseHook):
    hook_name: ClassVar[str] = ""
    reader_plugin: ClassVar[str | None] = None
    writer_plugin: ClassVar[str | None] = None
    connection_fields: ClassVar[dict[str, str]] = {}

    @classmethod
    def accepts_plugin(cls, role: str, plugin: str) -> bool:
        return plugin == (cls.reader_plugin if role == "reader" else cls.writer_plugin)

    @classmethod
    def reader(
        cls,
        *,
        conn_id: str | None = None,
        plugin_parameters: dict | None = None,
        connection_bindings: dict | None = None,
        **parameters: Any,
    ) -> dict:
        return cls._spec("reader", conn_id, plugin_parameters, connection_bindings, parameters)

    @classmethod
    def writer(
        cls,
        *,
        conn_id: str | None = None,
        plugin_parameters: dict | None = None,
        connection_bindings: dict | None = None,
        **parameters: Any,
    ) -> dict:
        return cls._spec("writer", conn_id, plugin_parameters, connection_bindings, parameters)

    @classmethod
    def _spec(
        cls,
        role: str,
        conn_id: str | None,
        plugin_parameters: dict | None,
        connection_bindings: dict | None,
        parameters: dict,
    ) -> dict:
        plugin = cls.reader_plugin if role == "reader" else cls.writer_plugin
        if not plugin:
            raise DataXConfigError(f"{cls.__name__} does not support {role}")
        if not PLUGIN_NAME.fullmatch(plugin):
            raise DataXConfigError("Invalid DataX plugin name")
        if conn_id is not None and (not isinstance(conn_id, str) or not conn_id.strip()):
            raise DataXConfigError("conn_id must be a nonempty string")
        native = cls.normalize(role, merge_parameters(parameters, plugin_parameters))
        bindings = json_copy(connection_bindings or {})
        if not isinstance(bindings, dict):
            raise DataXConfigError("connection_bindings must be a dict")
        for path, reference in bindings.items():
            pointer_parts(path)
            cls._validate_reference(reference)
        return json_copy(
            {
                "hook": cls.hook_name,
                "role": role,
                "plugin": plugin,
                "conn_id": conn_id,
                "parameters": native,
                "connection_bindings": bindings,
            }
        )

    @classmethod
    def normalize(cls, role: str, parameters: dict) -> dict:
        return parameters

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        """Validate final native plugin configuration without opening a database."""

    @staticmethod
    def _validate_reference(reference: Any) -> None:
        if not isinstance(reference, dict) or set(reference) != {"conn_id", "field"}:
            raise DataXConfigError("Each binding requires exactly conn_id and field")
        if not isinstance(reference["conn_id"], str) or not reference["conn_id"].strip():
            raise DataXConfigError("Binding conn_id must be a nonempty string")
        field = reference["field"]
        if not isinstance(field, str) or not (
            field in {"host", "port", "schema", "login", "password"}
            or field.startswith("extra.")
            and len(field) > 6
        ):
            raise DataXConfigError("Binding field must name a Connection attribute or extra.<key>")

    @staticmethod
    def connection_value(connection: Any, field: str) -> Any:
        if field.startswith("extra."):
            return connection.extra_dejson.get(field[6:])
        return getattr(connection, field, None)

    def resolve(self, spec: dict, *, resolve_connections: bool, redactor: SecretRedactor) -> dict:
        parameters = copy.deepcopy(spec["parameters"])
        conn_id = spec.get("conn_id")
        connection = None
        if conn_id and resolve_connections:
            connection = self.get_connection(conn_id)
            redactor.add(connection.password)
            redactor.collect(connection.extra_dejson)
        for path, reference in spec.get("connection_bindings", {}).items():
            self._validate_reference(reference)
            if resolve_connections:
                bound_connection = self.get_connection(reference["conn_id"])
                redactor.add(bound_connection.password)
                redactor.collect(bound_connection.extra_dejson)
                value = self.connection_value(bound_connection, reference["field"])
                if value is None:
                    raise DataXConfigError(f"Missing connection field for binding {path}")
                redactor.add(value)  # A binding may put credentials under an arbitrary plugin key.
            else:
                value = f"<connection:{reference['conn_id']}.{reference['field']}>"
            set_pointer(parameters, path, json_copy(value))
        if conn_id:
            self.inject_connection(parameters, conn_id, connection, resolve_connections, role=spec["role"])
        self.validate(spec["role"], parameters)
        redactor.collect(parameters)
        return {"name": spec["plugin"], "parameter": parameters}

    def inject_connection(
        self, parameters: dict, conn_id: str, connection: Any, resolve_connections: bool, *, role: str
    ) -> None:
        for target, field in self.connection_fields.items():
            if target in parameters:
                continue
            value = (
                self.connection_value(connection, field)
                if resolve_connections
                else (f"<connection:{conn_id}.{field}>")
            )
            if value is not None:
                parameters[target] = value


def build_endpoint(spec: dict, role: str, *, resolve_connections: bool, redactor: SecretRedactor) -> dict:
    if not isinstance(spec, dict):
        raise DataXConfigError("Endpoints must be Hook.reader()/writer() configuration dictionaries")
    spec = json_copy(spec)
    expected = {"hook", "role", "plugin", "conn_id", "parameters", "connection_bindings"}
    if set(spec) != expected or spec["role"] != role or not isinstance(spec["parameters"], dict):
        raise DataXConfigError(f"Malformed {role} endpoint specification")
    if (
        not isinstance(spec["hook"], str)
        or not isinstance(spec["plugin"], str)
        or not isinstance(spec["connection_bindings"], dict)
        or spec["conn_id"] is not None
        and not isinstance(spec["conn_id"], str)
    ):
        raise DataXConfigError(f"Malformed {role} endpoint field types")
    cls = REGISTRY.get(spec["hook"])
    if cls is None:
        raise DataXConfigError("Unregistered DataX hook; import its registration module on the worker")
    if not cls.accepts_plugin(role, spec["plugin"]):
        raise DataXConfigError("Endpoint plugin does not match the registered hook capability")
    return cls().resolve(spec, resolve_connections=resolve_connections, redactor=redactor)
