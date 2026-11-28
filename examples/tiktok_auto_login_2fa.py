"""
TikTok Mobile Auto-Login API (/v1/tiktok/auto_login)
Supports:
  1. Hotmail / Outlook OAuth2 auto-OTP reader (refresh_token or account_line)
  2. 2-step Gmail / custom email OTP login with stateful device session
  3. 2FA bypass (error_code=2135): Password/PIN (challenge_type=3/12) & TOTP Authenticator (challenge_type=14)
Docs: https://chocode.com.vn/api-docs
"""
import os
import requests

API_KEY = os.getenv("CHOCODE_API_KEY", "tk_live_your_api_key_here")
BASE_URL = "https://tiktok-app.chocode.com.vn"

def login_hotmail_oauth(account_line: str, totp_secret: str = ""):
    """1-step Hotmail OAuth2 login: email|pass|refresh_token|client_id"""
    payload = {"account_line": account_line}
    if totp_secret:
        payload["totp_secret"] = totp_secret
    resp = requests.post(
        f"{BASE_URL}/v1/tiktok/auto_login",
        headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
        json=payload,
        timeout=60,
    )
    return resp.json()

def login_gmail_step1_send_otp(email: str):
    """Step 1: Send 6-digit OTP to Gmail and keep mobile device session alive"""
    resp = requests.post(
        f"{BASE_URL}/v1/tiktok/auto_login",
        headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
        json={"email": email},
        timeout=30,
    )
    return resp.json()

def login_gmail_step2_verify_otp(email: str, code: str, password: str = "", totp_secret: str = ""):
    """Step 2: Verify 6-digit OTP + optional 2FA password or Base32 TOTP secret"""
    payload = {"email": email, "code": code}
    if password:
        payload["password"] = password
    if totp_secret:
        payload["totp_secret"] = totp_secret
    resp = requests.post(
        f"{BASE_URL}/v1/tiktok/auto_login",
        headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
        json=payload,
        timeout=45,
    )
    return resp.json()
