"""
Shopee Visual Product Search (API #66 & #67) + Auto Affiliate Link Generator
Docs & API Key: https://chocode.com.vn/api-docs
Plans: https://chocode.com.vn/apis/shopee-affiliate & https://chocode.com.vn/apis/shopee
"""
import os
import requests

API_KEY = os.getenv("CHOCODE_API_KEY", "tk_live_your_api_key_here")
SHOPEE_API = "https://shopee-api.chocode.com.vn"
AFFILIATE_API = "https://shopee-affiliate.chocode.com.vn"

def search_shopee_by_image_url(image_url: str, limit: int = 10):
    """Endpoint #66: POST /v1/shopee/search_by_image (URL / Base64 / Image ID)"""
    resp = requests.post(
        f"{SHOPEE_API}/v1/shopee/search_by_image",
        headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
        json={"image_url": image_url, "limit": limit},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()

def search_shopee_by_image_file(file_path: str):
    """Endpoint #67: POST /v1/shopee/search_by_image_binary (Multipart upload)"""
    with open(file_path, "rb") as f:
        resp = requests.post(
            f"{SHOPEE_API}/v1/shopee/search_by_image_binary",
            headers={"X-API-Key": API_KEY},
            files={"file": (os.path.basename(file_path), f, "image/jpeg")},
            timeout=25,
        )
    resp.raise_for_status()
    return resp.json()

def generate_affiliate_shortlink(origin_url: str, sub_ids=None):
    """Convert any Shopee product URL into an Affiliate tracking shortlink"""
    resp = requests.post(
        f"{AFFILIATE_API}/v1/affiliate/generate_shortlink",
        headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
        json={"origin_url": origin_url, "sub_ids": sub_ids or ["telegram_img_bot"]},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()

if __name__ == "__main__":
    print("Testing Shopee Image Search + Affiliate Link workflow via ChoCode API...")
