"""JSON-safe endpoint configuration, explicit aliases, and JSON Pointer bindings."""

from __future__ import annotations

import copy
import json
import math
import re
from typing import Any

from datax.exceptions import DataXConfigError

ALIASES = {
    "columns": "column",
    "tables": "table",
    "jdbc_url": "jdbcUrl",
    "query_sql": "querySql",
    "split_pk": "splitPk",
    "fetch_size": "fetchSize",
    "write_mode": "writeMode",
    "pre_sql": "preSql",
    "post_sql": "postSql",
    "batch_size": "batchSize",
    "default_fs": "defaultFS",
    "file_type": "fileType",
    "file_name": "fileName",
    "field_delimiter": "fieldDelimiter",
    "null_format": "nullFormat",
    "date_format": "dateFormat",
    "file_format": "fileFormat",
    "skip_header": "skipHeader",
    "hadoop_config": "hadoopConfig",
    "have_kerberos": "haveKerberos",
    "kerberos_keytab_file_path": "kerberosKeytabFilePath",
    "kerberos_principal": "kerberosPrincipal",
    "connect_pattern": "connectPattern",
    "max_traversal_level": "maxTraversalLevel",
    "csv_reader_config": "csvReaderConfig",
    "access_id": "accessId",
    "access_key": "accessKey",
    "odps_server": "odpsServer",
    "tunnel_server": "tunnelServer",
    "split_mode": "splitMode",
    "package_authorized_project": "packageAuthorizedProject",
    "is_compress": "isCompress",
    "instance_name": "instanceName",
    "primary_key": "primaryKey",
    "new_version": "newVersion",
    "enable_auto_increment": "enableAutoIncrement",
    "is_timeseries_table": "isTimeseriesTable",
    "hbase_config": "hbaseConfig",
    "rowkey_column": "rowkeyColumn",
    "version_column": "versionColumn",
    "max_version": "maxVersion",
    "scan_cache_size": "scanCacheSize",
    "scan_batch_size": "scanBatchSize",
    "null_mode": "nullMode",
    "wal_flag": "walFlag",
    "write_buffer_size": "writeBufferSize",
    "db_name": "dbName",
    "collection_name": "collectionName",
    "auth_db": "authDb",
    "upsert_info": "upsertInfo",
    "user_name": "userName",
    "user_password": "userPassword",
    "slice_record_count": "sliceRecordCount",
    "print_records": "print",
    "alias_mode": "aliasMode",
    "ignore_write_error": "ignoreWriteError",
    "ignore_parse_error": "ignoreParseError",
    "multi_thread": "multiThread",
    "try_size": "trySize",
    "write_format": "writeFormat",
    "expire_time": "expireTime",
    "over_write": "overWrite",
    "life_cycle": "lifeCycle",
    "buffer_size": "bufferSize",
    "max_file_size": "maxFileSize",
}
PLUGIN_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")


def json_copy(value: Any) -> Any:
    """Reject custom objects, non-string keys and NaN before Airflow serialization."""

    def check(item: Any) -> None:
        if item is None or isinstance(item, (str, bool, int)):
            return
        if isinstance(item, float) and math.isfinite(item):
            return
        if isinstance(item, list):
            for child in item:
                check(child)
            return
        if isinstance(item, dict) and all(isinstance(key, str) for key in item):
            for child in item.values():
                check(child)
            return
        raise DataXConfigError("Configuration must contain only JSON-compatible values")

    check(value)
    return copy.deepcopy(value)


def merge_parameters(parameters: dict, plugin_parameters: dict | None) -> dict:
    native: dict = {}
    for key, value in parameters.items():
        if value is None:
            continue
        name = ALIASES.get(key, key)
        if name in native:
            raise DataXConfigError(f"Conflicting aliases for parameter {name}")
        native[name] = value
    if plugin_parameters is not None and not isinstance(plugin_parameters, dict):
        raise DataXConfigError("plugin_parameters must be a dict using native DataX field names")
    for key, value in (plugin_parameters or {}).items():
        if key in native:
            raise DataXConfigError(f"Duplicate parameter {key} in plugin_parameters")
        native[key] = value
    return json_copy(native)


def string_list(value: Any, field: str) -> list[str]:
    if isinstance(value, str) and value.strip():
        return [value]
    if isinstance(value, list) and value and all(isinstance(v, str) and v.strip() for v in value):
        return value
    raise DataXConfigError(f"{field} must be a nonempty string or list of strings")


def require(parameters: dict, *fields: str) -> None:
    for field in fields:
        if field not in parameters or parameters[field] is None or parameters[field] == "":
            raise DataXConfigError(f"Missing required DataX parameter {field}")


def nonempty_list(parameters: dict, field: str, *, allow_wildcard: bool = False) -> None:
    value = parameters.get(field)
    if allow_wildcard and value == ["*"]:
        return
    if not isinstance(value, list) or not value:
        raise DataXConfigError(f"{field} must be a nonempty list")


def is_template(value: Any) -> bool:
    return isinstance(value, str) and ("{{" in value or "{%" in value or value.startswith("<connection:"))


def choice(parameters: dict, field: str, choices: tuple[str, ...], *, required: bool = False) -> None:
    value = parameters.get(field)
    if value is None and not required:
        return
    if is_template(value):
        return
    if not isinstance(value, str) or value not in choices:
        raise DataXConfigError(f"{field} must be one of {', '.join(choices)}")


def pointer_parts(pointer: str) -> list[str]:
    if not isinstance(pointer, str) or not pointer.startswith("/"):
        raise DataXConfigError("Connection binding paths must be JSON Pointers starting with /")
    parts = pointer[1:].split("/")
    for part in parts:
        if re.search(r"~(?![01])", part):
            raise DataXConfigError("Invalid escape in connection binding JSON Pointer")
    return [part.replace("~1", "/").replace("~0", "~") for part in parts]


def set_pointer(document: dict, pointer: str, value: Any, *, allow_existing: bool = False) -> None:
    parts = pointer_parts(pointer)
    parent: Any = document
    for part in parts[:-1]:
        if isinstance(parent, list):
            if not part.isdigit() or int(part) >= len(parent):
                raise DataXConfigError("Connection binding refers to a nonexistent array element")
            parent = parent[int(part)]
        elif isinstance(parent, dict):
            parent = parent.setdefault(part, {})
        else:
            raise DataXConfigError("Connection binding traverses a scalar value")
    key = parts[-1]
    if isinstance(parent, list):
        if not key.isdigit() or int(key) >= len(parent):
            raise DataXConfigError("Connection binding refers to a nonexistent array element")
        if not allow_existing:
            raise DataXConfigError("Binding would overwrite an explicitly configured array value")
        parent[int(key)] = value
    elif isinstance(parent, dict):
        if key in parent and not allow_existing:
            raise DataXConfigError(f"Binding conflicts with explicit parameter at {pointer}")
        parent[key] = value
    else:
        raise DataXConfigError("Connection binding target is a scalar value")


def ensure_json(value: Any) -> str:
    return json.dumps(json_copy(value), ensure_ascii=False, allow_nan=False, indent=2)
