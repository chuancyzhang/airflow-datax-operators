"""DataX access key base adapter."""

from __future__ import annotations

from datax.hooks.base import BaseDataXHook


class AccessKeyDataXHook(BaseDataXHook):
    connection_fields = {"accessId": "login", "accessKey": "password", "endpoint": "extra.endpoint"}


__all__ = ["AccessKeyDataXHook"]
