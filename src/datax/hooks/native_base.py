"""DataX native base adapter."""

from __future__ import annotations

from typing import ClassVar

from datax.config import nonempty_list, require
from datax.hooks.base import BaseDataXHook


class NativeDataXHook(BaseDataXHook):
    required_reader: ClassVar[tuple[str, ...]] = ()
    required_writer: ClassVar[tuple[str, ...]] = ()
    list_fields: ClassVar[tuple[str, ...]] = ("column",)

    @classmethod
    def validate(cls, role: str, parameters: dict) -> None:
        required = cls.required_reader if role == "reader" else cls.required_writer
        require(parameters, *required)
        for field in cls.list_fields:
            if field in parameters:
                nonempty_list(parameters, field)


__all__ = ["NativeDataXHook"]
