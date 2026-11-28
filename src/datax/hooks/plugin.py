"""DataX plugin adapter."""

from __future__ import annotations

from datax.config import PLUGIN_NAME
from datax.exceptions import DataXConfigError
from datax.hooks.base import BaseDataXHook, register_hook


@register_hook
class PluginDataXHook(BaseDataXHook):
    """Explicit escape hatch for plugins outside the reviewed catalog."""

    hook_name = "plugin"
    reader_plugin = "customreader"
    writer_plugin = "customwriter"

    @classmethod
    def accepts_plugin(cls, role: str, plugin: str) -> bool:
        return isinstance(plugin, str) and PLUGIN_NAME.fullmatch(plugin) is not None

    @classmethod
    def reader(cls, *, plugin: str, **kwargs) -> dict:
        if not cls.accepts_plugin("reader", plugin):
            raise DataXConfigError("Invalid DataX plugin name")
        spec = super().reader(**kwargs)
        spec["plugin"] = plugin
        return spec

    @classmethod
    def writer(cls, *, plugin: str, **kwargs) -> dict:
        if not cls.accepts_plugin("writer", plugin):
            raise DataXConfigError("Invalid DataX plugin name")
        spec = super().writer(**kwargs)
        spec["plugin"] = plugin
        return spec


__all__ = ["PluginDataXHook"]
