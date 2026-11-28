"""Errors deliberately contain field names, never configuration values."""


class DataXError(Exception):
    """Base error for DataX integration."""


class DataXConfigError(DataXError, ValueError):
    """Invalid endpoint or job configuration."""


class DataXEnvironmentError(DataXError):
    """Missing or incompatible local runtime."""


class DataXExecutionError(DataXError):
    """DataX exited unsuccessfully."""


class DataXTimeoutError(DataXExecutionError, TimeoutError):
    """DataX exceeded its process timeout."""


class DataXCancelledError(DataXExecutionError):
    """DataX was cancelled."""
