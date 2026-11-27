/**
 * ChoCode Shopee Affiliate API Example — Shortlinks (shp.ee) & Extra Commissions
 * Docs & Free API Key: https://chocode.com.vn/api-docs?platform=shopee-affiliate
 * Plans & Pricing: https://chocode.com.vn/apis/shopee-affiliate
 */

const BASE_URL = "https://shopee-affiliate-api.chocode.com.vn";
const API_KEY = process.env.CHOCODE_API_KEY || "YOUR_CHOCODE_API_KEY";

export async function createAffiliateShortlink(originUrl, subIds = ["chocode", "campaign1"]) {
  const res = await fetch(`${BASE_URL}/v1/affiliate/shortlink`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": API_KEY,
    },
    body: JSON.stringify({ originUrl, subIds }),
  });
  return await res.json();
}

console.log("Test live at: https://chocode.com.vn/api-docs?platform=shopee-affiliate");
