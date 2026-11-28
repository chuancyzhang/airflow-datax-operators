"""DataX file base adapter."""

from __future__ import annotations

from datax.config import choice, is_template, nonempty_list, require
from datax.exceptions import DataXConfigError


def typed_columns(parameters: dict, *, allow_star: bool = False, names: bool = False) -> None:
    nonempty_list(parameters, "column")
    if allow_star and parameters["column"] == ["*"]:
        return
    for column in parameters["column"]:
        if not isinstance(column, dict):
            raise DataXConfigError("This plugin requires typed column dictionaries")
        require(column, "type")
        if names:
            require(column, "name")
        elif ("index" in column) == ("value" in column):
            raise DataXConfigError("File reader columns require exactly one of index or value")


def delimiter(parameters: dict, *, required: bool = False) -> None:
    if required:
        require(parameters, "fieldDelimiter")
    value = parameters.get("fieldDelimiter")
    if value is not None and not is_template(value):
        if not isinstance(value, str) or len(value.encode("utf-16-le")) != 2:
            raise DataXConfigError("fieldDelimiter must be one Java character")


def file_write_mode(parameters: dict) -> None:
    mode = parameters.get("writeMode")
    if isinstance(mode, str) and not is_template(mode):
        parameters["writeMode"] = mode.lower()
    choice(parameters, "writeMode", ("append", "nonconflict", "truncate"), required=True)
