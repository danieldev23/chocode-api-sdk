"""
ChoCode TikTok Mobile App API Example — Automated Login with OTP & 2FA Bypass
Docs & Free API Key: https://chocode.com.vn/api-docs?platform=tiktok-app
Plans & Pricing: https://chocode.com.vn/apis/tiktok-app
"""
import os
import requests

BASE_URL = "https://tiktok-app.chocode.com.vn"
API_KEY = os.environ.get("CHOCODE_API_KEY", "YOUR_CHOCODE_API_KEY")


def tiktok_auto_login_hotmail(account_line: str, totp_secret: str = "") -> dict:
    """
    Flow 1: Hotmail/Outlook with OAuth2 refresh_token (email|pass|refresh_token|client_id).
    Automatically sends OTP, reads 6-digit code via Microsoft OAuth2, logs in, and solves 2FA.
    """
    payload = {"account_line": account_line}
    if totp_secret:
        payload["totp_secret"] = totp_secret
    resp = requests.post(
        f"{BASE_URL}/v1/tiktok/auto_login",
        headers={"X-API-Key": API_KEY},
        json=payload,
        timeout=45,
    )
    return resp.json()


def tiktok_gmail_step1_send_otp(email: str) -> dict:
    """Flow 2 (Step 1): Request 6-digit OTP to Gmail while keeping device session warm."""
    resp = requests.post(
        f"{BASE_URL}/v1/tiktok/auto_login",
        headers={"X-API-Key": API_KEY},
        json={"email": email},
        timeout=20,
    )
    return resp.json()


def tiktok_gmail_step2_verify_otp(email: str, code: str, password: str = "", totp_secret: str = "") -> dict:
    """Flow 2 (Step 2): Submit 6-digit OTP + optional 2FA password or Base32 TOTP secret."""
    payload = {"email": email, "code": code}
    if password:
        payload["password"] = password
    if totp_secret:
        payload["totp_secret"] = totp_secret
    resp = requests.post(
        f"{BASE_URL}/v1/tiktok/auto_login",
        headers={"X-API-Key": API_KEY},
        json=payload,
        timeout=30,
    )
    return resp.json()


if __name__ == "__main__":
    print("Interactive Playground: https://chocode.com.vn/api-docs?platform=tiktok-app")
