# ChoCode API SDK & MCP Server — Shopee, Shopee Affiliate, Lazada, Taobao & TikTok Mobile APIs

[![API Playground](https://img.shields.io/badge/API_Playground-chocode.com.vn-2563eb?style=for-the-badge)](https://chocode.com.vn/api-docs)
[![Pricing & Free Tier](https://img.shields.io/badge/Free_Tier_%26_Plans-chocode.com.vn%2Fapis-00d492?style=for-the-badge)](https://chocode.com.vn/apis)
[![MCP Server](https://img.shields.io/badge/MCP-Ready-7c3aed?style=for-the-badge)](#mcp-server-for-cursor-claude--ai-agents)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

Zero-dependency **Python SDK**, **Node.js / TypeScript SDK**, and **MCP Server** for **[ChoCode API Hub](https://chocode.com.vn/apis)** — **1,268 RESTful JSON endpoints** across **Shopee, Shopee Affiliate, TikTok Mobile, Lazada, Taobao, Muse from Meta, ChatGPT, and Gemini**.

- **Interactive API Playground (`curl` / Python / JS / Node / PHP):** https://chocode.com.vn/api-docs
- **Free Tier & Monthly Plans (from ~$8/mo):** https://chocode.com.vn/apis
- **Machine-Readable Endpoint Index (`llms.txt`):** https://chocode.com.vn/llms-full.txt

---

## Why ChoCode API Hub?

Southeast Asian and Chinese platforms enforce heavy request signing (`x-sap-sec` on Shopee, `X-Argus` / `X-Gorgon` / `X-Ladon` + `TicketGuard` on TikTok Mobile, MTOP signing on Lazada & Taobao). ChoCode handles device emulation, signing, and session isolation behind a single `X-API-Key` header:

| Platform | Base URL | Endpoints | Common Use Cases | Playground |
| --- | --- | --- | --- | --- |
| **Shopee API** | `https://shopee-api.chocode.com.vn` | **392** | Product PDP, Visual Image Search, Shop Catalogs, Request Signing | [Open Docs](https://chocode.com.vn/api-docs?platform=shopee) |
| **Shopee Affiliate API** | `https://shopee-affiliate.chocode.com.vn` | **112** | `shp.ee` Shortlinks, Commission Campaigns, Dashboard Analytics | [Open Docs](https://chocode.com.vn/api-docs?platform=shopee-affiliate) |
| **Lazada API** | `https://lazada-api.chocode.com.vn` | **207** | Signed MTOP Search & PDP, Wishlist, Cart & Shop Data | [Open Docs](https://chocode.com.vn/api-docs?platform=lazada) |
| **Taobao API** | `https://taobao-api.chocode.com.vn` | **207** | Signed MTOP Product Search, Item Detail, Taoke Affiliate | [Open Docs](https://chocode.com.vn/api-docs?platform=taobao) |
| **TikTok Mobile API** | `https://tiktok-app.chocode.com.vn` | **132** | No-Watermark Video Detail, Explore Feed, Auto-Login + 2FA | [Open Docs](https://chocode.com.vn/api-docs?platform=tiktok-app) |
| **Muse from Meta API** | — | **169** | AI Agent & Meta Social Automation Endpoints | [Open Docs](https://chocode.com.vn/api-docs?platform=muse) |

- **Monthly Free Tier ($0/mo)** on every API key to prototype without a card.
- **24/7 Automated Global Top-Ups** via **USDT (BEP-20)** on-chain wallet funding (plus VietQR in Vietnam).
- **Zero-Log Per-Key Cookie Vault** isolated strictly to your `X-API-Key` ([Privacy Policy](https://chocode.com.vn/privacy)).

---

## Python SDK (Zero Dependencies)

Install directly from GitHub:

```bash
pip install "git+https://github.com/danieldev23/chocode-api-sdk.git"
```

```python
from chocode import ChoCodeClient

client = ChoCodeClient(api_key="YOUR_CHOCODE_API_KEY")  # or set CHOCODE_API_KEY

# 1. Shopee Product Detail (GET /v1/shopee/get_item_detail)
item = client.shopee_get_item_detail(shop_id=37251933, item_id=41412722725)

# 2. Lazada MTOP Request Signing (POST /v1/lazada/sign_request)
signed_lazada = client.lazada_sign_request(
    "mtop.lazada.gsearch.filtersearch",
    data={"q": "iphone 15", "page": "1"},
)

# 3. TikTok Mobile Video Detail (GET /v1/tiktok/get_video_detail)
video = client.tiktok_get_video_detail("7708127838637018369")

# 4. Call any of the 1,268 endpoints via generic request()
custom = client.request(
    "taobao",
    "POST",
    "/v1/taobao/sign_request",
    json_body={"api": "mtop.taobao.wireless.home.newface.awesome.newget", "v": "1.0", "data": {"containerId": "newface_home_main"}},
)
```

---

## Node.js / TypeScript SDK (Node 18+, Zero Dependencies)

Import [`js/index.mjs`](js/index.mjs) directly (includes TypeScript declarations in [`js/index.d.ts`](js/index.d.ts)):

```javascript
import { ChoCodeClient } from "./js/index.mjs";

const client = new ChoCodeClient({ apiKey: process.env.CHOCODE_API_KEY });

const item = await client.shopeeGetItemDetail(37251933, 41412722725);
const shortlink = await client.shopeeAffiliateShortlink("https://shopee.vn/product/37251933/41412722725");
const video = await client.tiktokGetVideoDetail("7708127838637018369");
```

---

## MCP Server for Cursor, Claude & AI Agents

Expose ChoCode e-commerce and TikTok tools directly to **Cursor**, **Claude Desktop**, **Windsurf**, or **Antigravity** over stdio JSON-RPC:

```json
{
  "mcpServers": {
    "chocode": {
      "command": "chocode-mcp",
      "env": {
        "CHOCODE_API_KEY": "YOUR_CHOCODE_API_KEY"
      }
    }
  }
}
```

Available MCP tools: `chocode_call_endpoint`, `shopee_get_item_detail`, `shopee_search_by_image`, `shopee_affiliate_shortlink`, `lazada_sign_mtop`, `taobao_sign_mtop`, `tiktok_get_video_detail`, `tiktok_get_explore_feed`.

---

## Standalone Script Examples

See [`examples/`](examples/) for standalone workflow scripts:
- [`examples/shopee_image_search.py`](examples/shopee_image_search.py) — Shopee visual product search
- [`examples/shopee_affiliate_shortlink.mjs`](examples/shopee_affiliate_shortlink.mjs) — Affiliate shortlink generator
- [`examples/shopee_image_to_affiliate_bot.py`](examples/shopee_image_to_affiliate_bot.py) — Image search + affiliate link pipeline
- [`examples/tiktok_mobile_auto_login_2fa.py`](examples/tiktok_mobile_auto_login_2fa.py) — TikTok Mobile OAuth2/OTP/2FA flow

---

## Development & Tests

```bash
python3 -m unittest discover -s tests -v
node --test tests/test_js_sdk.mjs
```

---

## Tiếng Việt — SDK & MCP Server chính thức cho ChoCode.com.vn

**[ChoCode.com.vn](https://chocode.com.vn)** cung cấp hơn **1.268 endpoints RESTful JSON** cho **Shopee, Shopee Affiliate, TikTok Mobile, Lazada, Taobao, Muse** với gói Free hàng tháng, tự động ký số (`x-sap-sec`, `X-Argus`/`TicketGuard`, `MTOP`) và nạp tiền tự động 24/7 qua **VietQR** hoặc **USDT (BEP-20)**.

- **Trang chủ:** https://chocode.com.vn
- **Bảng giá & Gói Free:** https://chocode.com.vn/apis
- **API Playground & Docs:** https://chocode.com.vn/api-docs
