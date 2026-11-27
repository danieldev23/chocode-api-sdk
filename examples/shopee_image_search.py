"""
ChoCode Shopee API Example — Visual Product Search & Product Detail (PDP)
Docs & Free API Key: https://chocode.com.vn/api-docs?platform=shopee
Plans & Pricing: https://chocode.com.vn/apis/shopee
"""
import os
import requests

BASE_URL = "https://shopee-api.chocode.com.vn"
API_KEY = os.environ.get("CHOCODE_API_KEY", "YOUR_CHOCODE_API_KEY")


def search_shopee_by_image(image_url: str) -> dict:
    """Finds visually similar or cheaper products on Shopee from an image URL."""
    resp = requests.post(
        f"{BASE_URL}/v1/shopee/search_by_image",
        headers={"X-API-Key": API_KEY},
        json={"image_url": image_url},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    print("Get your free X-API-Key at https://chocode.com.vn/api-docs")
