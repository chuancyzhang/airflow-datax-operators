"""Local log redaction in addition to Airflow's central secret masker."""

from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import quote, quote_plus

SENSITIVE = re.compile(r"password|passwd|secret|access_?key|access_?id|token|private_?key", re.I)


class SecretRedactor:
    def __init__(self) -> None:
        self._values: set[str] = set()

    def add(self, value: Any) -> None:
        if not isinstance(value, str) or not value:
            return
        variants = {
            value,
            json.dumps(value, ensure_ascii=False)[1:-1],
            json.dumps(value, ensure_ascii=True)[1:-1],
            quote(value, safe=""),
            quote_plus(value),
        }
        variants.update(value.splitlines())
        self._values.update(v for v in variants if v)
        from airflow.sdk.log import mask_secret

        mask_secret(value)

    def collect(self, item: Any) -> None:
        if isinstance(item, dict):
            for key, value in item.items():
                if SENSITIVE.search(key):
                    self._collect_values(value)
                self.collect(value)
        elif isinstance(item, list):
            for value in item:
                self.collect(value)

    def _collect_values(self, item: Any) -> None:
        if isinstance(item, str):
            self.add(item)
        elif isinstance(item, dict):
            for value in item.values():
                self._collect_values(value)
        elif isinstance(item, list):
            for value in item:
                self._collect_values(value)

    def text(self, value: str) -> str:
        for secret in sorted(self._values, key=len, reverse=True):
            value = value.replace(secret, "***")
        return value


def redact_configuration(item: Any) -> Any:
    if isinstance(item, dict):
        return {
            key: "***" if SENSITIVE.search(key) else redact_configuration(value)
            for key, value in item.items()
        }
    if isinstance(item, list):
        return [redact_configuration(value) for value in item]
    return item
