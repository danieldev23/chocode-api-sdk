"""Minimal stdio MCP server exposing ChoCode API Hub tools to AI coding agents."""

from __future__ import annotations

import json
import sys
from typing import Any, Callable, TextIO

from .client import PLATFORM_BASE_URLS, ChoCodeClient, ChoCodeError

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "chocode-mcp", "version": "1.0.0"}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "chocode_call_endpoint",
        "description": (
            "Call any endpoint across ChoCode API Hub (1,268 endpoints across shopee, "
            "shopee-affiliate, lazada, taobao, tiktok-app). Browse endpoints at "
            "https://chocode.com.vn/api-docs"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "platform": {"type": "string", "enum": sorted(PLATFORM_BASE_URLS)},
                "method": {"type": "string", "enum": ["GET", "POST", "PUT", "DELETE", "PATCH"]},
                "path": {"type": "string", "description": "Endpoint path, e.g. /v1/shopee/get_item_detail"},
                "params": {"type": "object", "description": "Optional URL query parameters"},
                "json_body": {"type": "object", "description": "Optional JSON request body"},
            },
            "required": ["platform", "method", "path"],
        },
    },
    {
        "name": "shopee_get_item_detail",
        "description": "Fetch Shopee product details by shop_id and item_id.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "shop_id": {"type": ["integer", "string"]},
                "item_id": {"type": ["integer", "string"]},
            },
            "required": ["shop_id", "item_id"],
        },
    },
    {
        "name": "shopee_search_by_image",
        "description": "Find visually similar products on Shopee from an image URL.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "image_url": {"type": "string"},
                "limit": {"type": "integer", "default": 10},
            },
            "required": ["image_url"],
        },
    },
    {
        "name": "shopee_affiliate_shortlink",
        "description": "Convert a Shopee URL into an Affiliate tracking shortlink (shp.ee).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "origin_url": {"type": "string"},
                "sub_ids": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["origin_url"],
        },
    },
    {
        "name": "lazada_sign_mtop",
        "description": "Generate signed MTOP parameters for a Lazada mobile API call.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "api": {"type": "string", "description": "e.g. mtop.lazada.gsearch.filtersearch"},
                "v": {"type": "string", "default": "1.0"},
                "data": {"type": "object"},
            },
            "required": ["api"],
        },
    },
    {
        "name": "taobao_sign_mtop",
        "description": "Generate signed MTOP parameters for a Taobao mobile API call.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "api": {"type": "string", "description": "e.g. mtop.taobao.wireless.home.newface.awesome.newget"},
                "v": {"type": "string", "default": "1.0"},
                "data": {"type": "object"},
            },
            "required": ["api"],
        },
    },
    {
        "name": "tiktok_get_video_detail",
        "description": "Fetch TikTok Mobile video detail (no watermark) by aweme_id.",
        "inputSchema": {
            "type": "object",
            "properties": {"aweme_id": {"type": "string"}},
            "required": ["aweme_id"],
        },
    },
    {
        "name": "tiktok_get_explore_feed",
        "description": "Fetch TikTok Mobile explore feed items.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "count": {"type": "integer", "default": 12},
                "tab_id": {"type": "integer", "default": 0},
                "pull_type": {"type": "integer", "default": 1},
            },
        },
    },
]


def _dispatch_tool(client: ChoCodeClient, name: str, args: dict[str, Any]) -> Any:
    handlers: dict[str, Callable[[], Any]] = {
        "chocode_call_endpoint": lambda: client.request(
            args["platform"],
            args["method"],
            args["path"],
            params=args.get("params"),
            json_body=args.get("json_body"),
        ),
        "shopee_get_item_detail": lambda: client.shopee_get_item_detail(args["shop_id"], args["item_id"]),
        "shopee_search_by_image": lambda: client.shopee_search_by_image(
            args["image_url"], limit=int(args.get("limit", 10))
        ),
        "shopee_affiliate_shortlink": lambda: client.shopee_affiliate_shortlink(
            args["origin_url"], sub_ids=args.get("sub_ids")
        ),
        "lazada_sign_mtop": lambda: client.lazada_sign_request(
            args["api"], v=str(args.get("v", "1.0")), data=args.get("data")
        ),
        "taobao_sign_mtop": lambda: client.taobao_sign_request(
            args["api"], v=str(args.get("v", "1.0")), data=args.get("data")
        ),
        "tiktok_get_video_detail": lambda: client.tiktok_get_video_detail(str(args["aweme_id"])),
        "tiktok_get_explore_feed": lambda: client.tiktok_get_explore_feed(
            count=int(args.get("count", 12)),
            tab_id=int(args.get("tab_id", 0)),
            pull_type=int(args.get("pull_type", 1)),
        ),
    }
    handler = handlers.get(name)
    if handler is None:
        raise KeyError(f"Unknown tool: {name}")
    return handler()


def handle_rpc_message(
    message: dict[str, Any],
    *,
    client_factory: Callable[[], ChoCodeClient] = ChoCodeClient,
) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request and return a response dict (or None for notifications)."""
    req_id = message.get("id")
    method = message.get("method")
    params = message.get("params") or {}

    # JSON-RPC notifications have no id and must not receive a response.
    if req_id is None:
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments") or {}
        try:
            client = client_factory()
            result = _dispatch_tool(client, tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}],
                    "isError": False,
                },
            }
        except KeyError as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": str(exc)},
            }
        except (ChoCodeError, ValueError) as exc:
            err_payload = getattr(exc, "payload", None)
            text = f"{exc}" + (f"\n{json.dumps(err_payload, ensure_ascii=False)}" if err_payload is not None else "")
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": text}], "isError": True},
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio(
    stdin: TextIO = sys.stdin,
    stdout: TextIO = sys.stdout,
    *,
    client_factory: Callable[[], ChoCodeClient] = ChoCodeClient,
) -> None:
    """Run line-delimited JSON-RPC MCP server loop over stdio."""
    for raw_line in stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}}
            stdout.write(json.dumps(resp) + "\n")
            stdout.flush()
            continue

        resp = handle_rpc_message(msg, client_factory=client_factory)
        if resp is not None:
            stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            stdout.flush()


def main() -> None:
    serve_stdio()


if __name__ == "__main__":
    main()
