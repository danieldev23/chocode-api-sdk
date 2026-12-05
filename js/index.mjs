/**
 * Zero-dependency ESM SDK for ChoCode API Hub (https://chocode.com.vn/api-docs).
 */

export const PLATFORM_BASE_URLS = Object.freeze({
  shopee: "https://shopee-api.chocode.com.vn",
  "shopee-affiliate": "https://shopee-affiliate.chocode.com.vn",
  lazada: "https://lazada-api.chocode.com.vn",
  taobao: "https://taobao-api.chocode.com.vn",
  "tiktok-app": "https://tiktok-app.chocode.com.vn",
});

export class ChoCodeError extends Error {
  /**
   * @param {string} message
   * @param {{ statusCode?: number, payload?: unknown }} [options]
   */
  constructor(message, options = {}) {
    super(message);
    this.name = "ChoCodeError";
    this.statusCode = options.statusCode ?? null;
    this.payload = options.payload ?? null;
  }
}

export class ChoCodeClient {
  /**
   * @param {{
   *   apiKey?: string,
   *   timeoutMs?: number,
   *   baseUrls?: Partial<Record<keyof typeof PLATFORM_BASE_URLS, string>>,
   *   fetchImpl?: typeof fetch
   * }} [options]
   */
  constructor(options = {}) {
    const apiKey = options.apiKey ?? process.env.CHOCODE_API_KEY ?? "";
    if (!apiKey) {
      throw new Error(
        "ChoCode API key is required. Pass { apiKey } or set CHOCODE_API_KEY (free key at https://chocode.com.vn/api-docs)."
      );
    }
    this.apiKey = apiKey;
    this.timeoutMs = options.timeoutMs ?? 30_000;
    this.baseUrls = { ...PLATFORM_BASE_URLS, ...(options.baseUrls ?? {}) };
    this.fetchImpl = options.fetchImpl ?? globalThis.fetch;
  }

  /**
   * @param {string} platform
   * @returns {string}
   */
  resolveBaseUrl(platform) {
    const key = platform.trim().toLowerCase();
    const baseUrl = this.baseUrls[key];
    if (!baseUrl) {
      throw new Error(`Unsupported platform '${platform}'. Expected one of: ${Object.keys(this.baseUrls).join(", ")}`);
    }
    return baseUrl.replace(/\/+$/, "");
  }

  /**
   * Send an authenticated request to any ChoCode endpoint.
   * @param {string} platform
   * @param {string} method
   * @param {string} path
   * @param {{ params?: Record<string, unknown>, jsonBody?: unknown, headers?: Record<string, string> }} [options]
   */
  async request(platform, method, path, options = {}) {
    const baseUrl = this.resolveBaseUrl(platform);
    const normalizedPath = path.startsWith("/") ? path : `/${path}`;
    const url = new URL(`${baseUrl}${normalizedPath}`);

    if (options.params) {
      for (const [k, v] of Object.entries(options.params)) {
        if (v !== undefined && v !== null) {
          url.searchParams.set(k, String(v));
        }
      }
    }

    const headers = {
      "X-API-Key": this.apiKey,
      Accept: "application/json",
      "User-Agent": "chocode-js-sdk/1.0.0",
      ...(options.headers ?? {}),
    };

    const init = {
      method: method.toUpperCase(),
      headers,
      signal: AbortSignal.timeout(this.timeoutMs),
    };

    if (options.jsonBody !== undefined) {
      init.body = JSON.stringify(options.jsonBody);
      if (!headers["Content-Type"]) {
        headers["Content-Type"] = "application/json";
      }
    }

    const resp = await this.fetchImpl(url.toString(), init);
    const raw = await resp.text();
    let payload = null;
    if (raw) {
      try {
        payload = JSON.parse(raw);
      } catch {
        payload = raw;
      }
    }

    if (!resp.ok) {
      throw new ChoCodeError(`ChoCode API returned HTTP ${resp.status} for ${init.method} ${normalizedPath}`, {
        statusCode: resp.status,
        payload,
      });
    }
    return payload;
  }

  shopeeGetItemDetail(shopId, itemId) {
    return this.request("shopee", "GET", "/v1/shopee/get_item_detail", {
      params: { shop_id: shopId, item_id: itemId },
    });
  }

  shopeeSearchByImage(imageUrl, limit = 10) {
    return this.request("shopee", "POST", "/v1/shopee/search_by_image", {
      jsonBody: { image_url: imageUrl, limit },
    });
  }

  shopeeAffiliateShortlink(originUrl, subIds) {
    const jsonBody = { originUrl };
    if (subIds) {
      jsonBody.subIds = subIds;
    }
    return this.request("shopee-affiliate", "POST", "/v1/affiliate/shortlink", { jsonBody });
  }

  lazadaSignRequest(api, v = "1.0", data = {}) {
    return this.request("lazada", "POST", "/v1/lazada/sign_request", {
      jsonBody: { api, v, data },
    });
  }

  taobaoSignRequest(api, v = "1.0", data = {}) {
    return this.request("taobao", "POST", "/v1/taobao/sign_request", {
      jsonBody: { api, v, data },
    });
  }

  tiktokGetVideoDetail(awemeId) {
    return this.request("tiktok-app", "GET", "/v1/tiktok/get_video_detail", {
      params: { aweme_id: awemeId },
    });
  }
}
