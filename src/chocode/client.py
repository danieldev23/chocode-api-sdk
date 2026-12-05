"""Zero-dependency HTTP client for ChoCode API Hub (https://chocode.com.vn/api-docs)."""

from __future__ import annotations

import json
import os
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

PLATFORM_BASE_URLS: dict[str, str] = {
    "shopee": "https://shopee-api.chocode.com.vn",
    "shopee-affiliate": "https://shopee-affiliate.chocode.com.vn",
    "lazada": "https://lazada-api.chocode.com.vn",
    "taobao": "https://taobao-api.chocode.com.vn",
    "tiktok-app": "https://tiktok-app.chocode.com.vn",
}


class ChoCodeError(RuntimeError):
    """Raised when a ChoCode API request fails or returns a non-2xx HTTP status."""

    def __init__(self, message: str, *, status_code: int | None = None, payload: Any = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


def _parse_response_body(raw: bytes) -> Any:
    if not raw:
        return None
    text = raw.decode("utf-8", errors="replace")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


class ChoCodeClient:
    """Client for ChoCode RESTful APIs authenticated via X-API-Key."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        timeout: float = 30.0,
        base_urls: dict[str, str] | None = None,
    ) -> None:
        resolved_key = api_key if api_key is not None else os.environ.get("CHOCODE_API_KEY", "")
        if not resolved_key:
            raise ValueError(
                "ChoCode API key is required. Pass api_key=... or set CHOCODE_API_KEY "
                "(get a free key at https://chocode.com.vn/api-docs)."
            )
        self.api_key = resolved_key
        self.timeout = timeout
        self.base_urls = {**PLATFORM_BASE_URLS, **(base_urls or {})}

    def resolve_base_url(self, platform: str) -> str:
        """Resolve canonical gateway Base URL for a ChoCode platform key."""
        normalized = platform.strip().lower()
        if normalized not in self.base_urls:
            supported = ", ".join(sorted(self.base_urls))
            raise ValueError(f"Unsupported platform '{platform}'. Expected one of: {supported}")
        return self.base_urls[normalized].rstrip("/")

    def request(
        self,
        platform: str,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        """Send an authenticated request to any ChoCode platform endpoint."""
        base_url = self.resolve_base_url(platform)
        normalized_path = path if path.startswith("/") else f"/{path}"
        url = f"{base_url}{normalized_path}"

        if params:
            filtered = {k: v for k, v in params.items() if v is not None}
            if filtered:
                url = f"{url}?{urlencode(filtered, doseq=True)}"

        req_headers = {
            "X-API-Key": self.api_key,
            "Accept": "application/json",
            "User-Agent": "chocode-python-sdk/1.0.0",
        }
        if headers:
            req_headers.update(headers)

        data: bytes | None = None
        if json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            req_headers.setdefault("Content-Type", "application/json")

        req = Request(url=url, data=data, headers=req_headers, method=method.upper())
        try:
            with urlopen(req, timeout=self.timeout) as resp:
                return _parse_response_body(resp.read())
        except HTTPError as exc:
            payload = _parse_response_body(exc.read())
            raise ChoCodeError(
                f"ChoCode API returned HTTP {exc.code} for {method.upper()} {normalized_path}",
                status_code=exc.code,
                payload=payload,
            ) from exc
        except URLError as exc:
            raise ChoCodeError(f"Network error calling {url}: {exc.reason}") from exc

    def shopee_get_item_detail(self, shop_id: int | str, item_id: int | str) -> Any:
        """Fetch Shopee product detail (GET /v1/shopee/get_item_detail)."""
        return self.request(
            "shopee",
            "GET",
            "/v1/shopee/get_item_detail",
            params={"shop_id": shop_id, "item_id": item_id},
        )

    def shopee_search_by_image(self, image_url: str, *, limit: int = 10) -> Any:
        """Search visually similar Shopee items by image URL (POST /v1/shopee/search_by_image)."""
        return self.request(
            "shopee",
            "POST",
            "/v1/shopee/search_by_image",
            json_body={"image_url": image_url, "limit": limit},
        )

    def shopee_sign_request(
        self,
        url: str,
        *,
        method: str = "GET",
        body: Any = None,
        profile: str = "android",
        include_base_headers: bool = True,
    ) -> Any:
        """Generate Shopee request signatures (POST /v1/shopee/sign_request)."""
        return self.request(
            "shopee",
            "POST",
            "/v1/shopee/sign_request",
            json_body={
                "url": url,
                "method": method,
                "body": body,
                "profile": profile,
                "include_base_headers": include_base_headers,
            },
        )

    def shopee_affiliate_shortlink(self, origin_url: str, *, sub_ids: list[str] | None = None) -> Any:
        """Create a Shopee Affiliate tracking shortlink (POST /v1/affiliate/shortlink)."""
        payload: dict[str, Any] = {"originUrl": origin_url}
        if sub_ids is not None:
            payload["subIds"] = sub_ids
        return self.request("shopee-affiliate", "POST", "/v1/affiliate/shortlink", json_body=payload)

    def shopee_affiliate_dashboard(self, start_time: int, end_time: int) -> Any:
        """Fetch Shopee Affiliate dashboard metrics (GET /v1/shopee_affiliate/get_dashboard_detail)."""
        return self.request(
            "shopee-affiliate",
            "GET",
            "/v1/shopee_affiliate/get_dashboard_detail",
            params={"start_time": start_time, "end_time": end_time},
        )

    def lazada_sign_request(self, api: str, *, v: str = "1.0", data: dict[str, Any] | None = None) -> Any:
        """Sign a Lazada MTOP request (POST /v1/lazada/sign_request)."""
        return self.request(
            "lazada",
            "POST",
            "/v1/lazada/sign_request",
            json_body={"api": api, "v": v, "data": data or {}},
        )

    def taobao_sign_request(self, api: str, *, v: str = "1.0", data: dict[str, Any] | None = None) -> Any:
        """Sign a Taobao MTOP request (POST /v1/taobao/sign_request)."""
        return self.request(
            "taobao",
            "POST",
            "/v1/taobao/sign_request",
            json_body={"api": api, "v": v, "data": data or {}},
        )

    def tiktok_get_video_detail(self, aweme_id: str) -> Any:
        """Fetch TikTok Mobile video metadata without watermark (GET /v1/tiktok/get_video_detail)."""
        return self.request(
            "tiktok-app",
            "GET",
            "/v1/tiktok/get_video_detail",
            params={"aweme_id": aweme_id},
        )

    def tiktok_get_explore_feed(self, *, count: int = 12, tab_id: int = 0, pull_type: int = 1) -> Any:
        """Fetch TikTok Mobile explore feed (POST /v1/tiktok/get_explore_feed)."""
        return self.request(
            "tiktok-app",
            "POST",
            "/v1/tiktok/get_explore_feed",
            json_body={"count": count, "tab_id": tab_id, "pull_type": pull_type},
        )
