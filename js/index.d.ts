export type ChoCodePlatform =
  | "shopee"
  | "shopee-affiliate"
  | "lazada"
  | "taobao"
  | "tiktok-app";

export declare const PLATFORM_BASE_URLS: Readonly<Record<ChoCodePlatform, string>>;

export declare class ChoCodeError extends Error {
  statusCode: number | null;
  payload: unknown;
  constructor(message: string, options?: { statusCode?: number; payload?: unknown });
}

export interface ChoCodeClientOptions {
  apiKey?: string;
  timeoutMs?: number;
  baseUrls?: Partial<Record<ChoCodePlatform, string>>;
  fetchImpl?: typeof fetch;
}

export declare class ChoCodeClient {
  apiKey: string;
  timeoutMs: number;
  baseUrls: Record<string, string>;
  constructor(options?: ChoCodeClientOptions);
  resolveBaseUrl(platform: string): string;
  request<T = unknown>(
    platform: ChoCodePlatform | string,
    method: string,
    path: string,
    options?: {
      params?: Record<string, unknown>;
      jsonBody?: unknown;
      headers?: Record<string, string>;
    }
  ): Promise<T>;
  shopeeGetItemDetail(shopId: number | string, itemId: number | string): Promise<unknown>;
  shopeeSearchByImage(imageUrl: string, limit?: number): Promise<unknown>;
  shopeeAffiliateShortlink(originUrl: string, subIds?: string[]): Promise<unknown>;
  lazadaSignRequest(api: string, v?: string, data?: Record<string, unknown>): Promise<unknown>;
  taobaoSignRequest(api: string, v?: string, data?: Record<string, unknown>): Promise<unknown>;
  tiktokGetVideoDetail(awemeId: string): Promise<unknown>;
}
