"""Official Python SDK and MCP server for ChoCode API Hub."""

from .client import PLATFORM_BASE_URLS, ChoCodeClient, ChoCodeError

__all__ = ["ChoCodeClient", "ChoCodeError", "PLATFORM_BASE_URLS"]
__version__ = "1.0.0"
