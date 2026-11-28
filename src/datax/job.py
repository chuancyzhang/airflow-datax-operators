"""Assemble one native DataX job from independently composable endpoints."""

from __future__ import annotations

from datax.config import json_copy
from datax.exceptions import DataXConfigError
from datax.hooks import BaseDataXHook  # noqa: F401 -- load built-in registrations
from datax.hooks.base import build_endpoint
from datax.security import SecretRedactor


def build_job(
    *,
    reader: dict,
    writer: dict,
    setting: dict | None = None,
    transformer: list | None = None,
    core: dict | None = None,
    common: dict | None = None,
    resolve_connections: bool = True,
    redactor: SecretRedactor | None = None,
) -> dict:
    """Generate native JSON structure; no user-maintained JSON files are involved.

    resolve_connections=False replaces connection fields with markers and performs only
    static validation. It never reads secrets or checks external system connectivity.
    """
    redactor = redactor or SecretRedactor()
    source = build_endpoint(reader, "reader", resolve_connections=resolve_connections, redactor=redactor)
    target = build_endpoint(writer, "writer", resolve_connections=resolve_connections, redactor=redactor)
    settings = json_copy(setting if setting is not None else {})
    if not isinstance(settings, dict):
        raise DataXConfigError("setting must be a dictionary")
    speed = settings.setdefault("speed", {"channel": 1})
    if not isinstance(speed, dict) or not speed:
        raise DataXConfigError("setting.speed must specify channel, byte or record")
    if not any(key in speed for key in ("channel", "byte", "record")):
        raise DataXConfigError("setting.speed must specify channel, byte or record")
    for field in ("channel", "byte", "record"):
        if field in speed and (type(speed[field]) is not int or speed[field] <= 0):
            raise DataXConfigError(f"setting.speed.{field} must be a positive integer after rendering")
    errors = settings.setdefault("errorLimit", {"record": 0})
    if not isinstance(errors, dict):
        raise DataXConfigError("setting.errorLimit must be a dictionary")
    if "record" in errors and (type(errors["record"]) is not int or errors["record"] < 0):
        raise DataXConfigError("errorLimit.record must be a nonnegative integer")
    if "percentage" in errors and (
        type(errors["percentage"]) not in (int, float) or not 0 <= errors["percentage"] <= 1
    ):
        raise DataXConfigError("errorLimit.percentage must be between 0 and 1")
    transforms = json_copy(transformer if transformer is not None else [])
    if not isinstance(transforms, list) or not all(
        isinstance(t, dict) and isinstance(t.get("name"), str) and isinstance(t.get("parameter", {}), dict)
        for t in transforms
    ):
        raise DataXConfigError("transformer must be a list of native name/parameter dictionaries")
    content = {"reader": source, "writer": target}
    if transforms:
        content["transformer"] = transforms
    job = {"job": {"setting": settings, "content": [content]}}
    for key, value in (("core", core), ("common", common)):
        if value is not None:
            if not isinstance(value, dict):
                raise DataXConfigError(f"{key} must be a dictionary")
            job[key] = json_copy(value)
    return job
