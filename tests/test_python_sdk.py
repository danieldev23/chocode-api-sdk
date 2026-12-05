"""Unit tests for ChoCode Python SDK and stdio MCP server."""

from __future__ import annotations

import io
import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from chocode import ChoCodeClient, ChoCodeError
from chocode.mcp_server import handle_rpc_message, serve_stdio


class _RecordedRequest:
    method: str = ""
    path: str = ""
    headers: dict[str, str] = {}
    body: bytes = b""


class _MockAPIHandler(BaseHTTPRequestHandler):
    last_request = _RecordedRequest()
    next_status = 200
    next_payload: dict = {"ok": True}

    def _handle(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length > 0 else b""
        _MockAPIHandler.last_request.method = self.command
        _MockAPIHandler.last_request.path = self.path
        _MockAPIHandler.last_request.headers = {k.lower(): v for k, v in self.headers.items()}
        _MockAPIHandler.last_request.body = body

        encoded = json.dumps(_MockAPIHandler.next_payload).encode("utf-8")
        self.send_response(_MockAPIHandler.next_status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self) -> None:
        self._handle()

    def do_POST(self) -> None:
        self._handle()

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


class TestChoCodeSDK(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = HTTPServer(("127.0.0.1", 0), _MockAPIHandler)
        cls.port = cls.server.server_port
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self) -> None:
        _MockAPIHandler.next_status = 200
        _MockAPIHandler.next_payload = {"ok": True}
        base = f"http://127.0.0.1:{self.port}"
        self.client = ChoCodeClient(
            api_key="test_key_123",
            base_urls={
                "shopee": base,
                "shopee-affiliate": base,
                "lazada": base,
                "taobao": base,
                "tiktok-app": base,
            },
        )

    def test_requires_api_key(self) -> None:
        with self.assertRaises(ValueError):
            ChoCodeClient(api_key="")

    def test_shopee_get_item_detail(self) -> None:
        _MockAPIHandler.next_payload = {"item": {"title": "Sample"}}
        res = self.client.shopee_get_item_detail(37251933, 41412722725)
        self.assertEqual(res, {"item": {"title": "Sample"}})
        self.assertEqual(_MockAPIHandler.last_request.method, "GET")
        self.assertEqual(
            _MockAPIHandler.last_request.path,
            "/v1/shopee/get_item_detail?shop_id=37251933&item_id=41412722725",
        )
        self.assertEqual(_MockAPIHandler.last_request.headers.get("x-api-key"), "test_key_123")

    def test_lazada_sign_request(self) -> None:
        self.client.lazada_sign_request("mtop.lazada.gsearch.filtersearch", data={"q": "iphone 15"})
        self.assertEqual(_MockAPIHandler.last_request.method, "POST")
        self.assertEqual(_MockAPIHandler.last_request.path, "/v1/lazada/sign_request")
        sent = json.loads(_MockAPIHandler.last_request.body.decode("utf-8"))
        self.assertEqual(sent, {"api": "mtop.lazada.gsearch.filtersearch", "v": "1.0", "data": {"q": "iphone 15"}})

    def test_http_error_raises_chocode_error(self) -> None:
        _MockAPIHandler.next_status = 401
        _MockAPIHandler.next_payload = {"detail": "Invalid X-API-Key"}
        with self.assertRaises(ChoCodeError) as ctx:
            self.client.tiktok_get_video_detail("7708127838637018369")
        self.assertEqual(ctx.exception.status_code, 401)
        self.assertEqual(ctx.exception.payload, {"detail": "Invalid X-API-Key"})

    def test_mcp_initialize_tools_list_and_call(self) -> None:
        init_resp = handle_rpc_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "chocode-mcp")

        list_resp = handle_rpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        tool_names = [t["name"] for t in list_resp["result"]["tools"]]
        self.assertIn("chocode_call_endpoint", tool_names)
        self.assertIn("shopee_get_item_detail", tool_names)

        _MockAPIHandler.next_payload = {"aweme_id": "7708127838637018369"}
        call_resp = handle_rpc_message(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "tiktok_get_video_detail", "arguments": {"aweme_id": "7708127838637018369"}},
            },
            client_factory=lambda: self.client,
        )
        self.assertFalse(call_resp["result"]["isError"])
        content = json.loads(call_resp["result"]["content"][0]["text"])
        self.assertEqual(content["aweme_id"], "7708127838637018369")

    def test_mcp_stdio_loop_ignores_notifications(self) -> None:
        stdin = io.StringIO(
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n"
            + json.dumps({"jsonrpc": "2.0", "id": 9, "method": "ping"}) + "\n"
        )
        stdout = io.StringIO()
        serve_stdio(stdin, stdout, client_factory=lambda: self.client)
        lines = [line for line in stdout.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1)
        self.assertEqual(json.loads(lines[0]), {"jsonrpc": "2.0", "id": 9, "result": {}})


if __name__ == "__main__":
    unittest.main()
