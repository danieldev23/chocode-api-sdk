import assert from "node:assert/strict";
import test from "node:test";
import { ChoCodeClient, ChoCodeError } from "../js/index.mjs";

test("ChoCodeClient requires API key", () => {
  assert.throws(() => new ChoCodeClient({ apiKey: "" }), /API key is required/);
});

test("shopeeGetItemDetail sends X-API-Key and query params", async () => {
  let capturedUrl = "";
  let capturedInit = null;
  const mockFetch = async (url, init) => {
    capturedUrl = url;
    capturedInit = init;
    return new Response(JSON.stringify({ ok: true, item_id: 41412722725 }), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    });
  };

  const client = new ChoCodeClient({ apiKey: "js_test_key", fetchImpl: mockFetch });
  const data = await client.shopeeGetItemDetail(37251933, 41412722725);

  assert.equal(data.ok, true);
  assert.equal(
    capturedUrl,
    "https://shopee-api.chocode.com.vn/v1/shopee/get_item_detail?shop_id=37251933&item_id=41412722725"
  );
  assert.equal(capturedInit.method, "GET");
  assert.equal(capturedInit.headers["X-API-Key"], "js_test_key");
});

test("non-2xx response throws ChoCodeError with statusCode and payload", async () => {
  const mockFetch = async () =>
    new Response(JSON.stringify({ error: "quota_exceeded" }), {
      status: 429,
      headers: { "Content-Type": "application/json" },
    });

  const client = new ChoCodeClient({ apiKey: "js_test_key", fetchImpl: mockFetch });
  await assert.rejects(
    () => client.taobaoSignRequest("mtop.taobao.wireless.home.newface.awesome.newget"),
    (err) => err instanceof ChoCodeError && err.statusCode === 429 && err.payload?.error === "quota_exceeded"
  );
});
