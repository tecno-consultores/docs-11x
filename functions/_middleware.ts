// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Tecno Consultores

export interface AnalyticsEngineDataPoint {
  indexes?: string[];
  blobs?: string[];
  doubles?: number[];
}

export interface AnalyticsEngineDatasetBinding {
  writeDataPoint(point: AnalyticsEngineDataPoint): void;
}

export interface EdgeAnalyticsEnv {
  WEBS_ANALYTICS?: AnalyticsEngineDatasetBinding;
}

export interface EdgeMiddlewareRequest extends Request {
  cf?: {
    country?: string;
    colo?: string;
  };
}

export interface EdgeMiddlewareContext {
  request: EdgeMiddlewareRequest;
  env?: EdgeAnalyticsEnv;
  next: () => Promise<Response>;
}

const AI_AGENT_UA_RE =
  /gptbot|chatgpt|claudebot|claude-web|anthropic|perplexity|oai-searchbot|bytespider|ccbot|google-extended|meta-externalagent/;
const SEARCH_BOT_UA_RE =
  /googlebot|bingbot|duckduckbot|applebot|slurp|yandex|baiduspider|facebookexternalhit|twitterbot|linkedinbot|telegrambot|whatsapp/;
const FEED_READER_UA_RE = /feed|rss|atom|newsblur|feedly|inoreader|miniflux/;
const SCRIPT_UA_RE =
  /curl\/|wget\/|python-|httpx|aiohttp|go-http-client|node-fetch|undici|axios/;

export function isPreviewHostname(hostname: string): boolean {
  return hostname.toLowerCase().endsWith(".pages.dev");
}

function resolveMediaContentKind(
  pathname: string,
  contentType: string,
): string {
  if (contentType.includes("text/markdown") || pathname.endsWith(".md")) {
    return "markdown";
  }
  if (contentType.includes("text/html")) {
    return "html";
  }
  return "other";
}

export function resolveContentKind(
  pathname: string,
  response: Response,
): string {
  if (response.status >= 300 && response.status < 400) {
    return "redirect";
  }
  if (response.status === 404 || response.status === 410) {
    return "not_found";
  }
  if (pathname === "/llms.txt" || pathname === "/llms-full.txt") {
    return "llms";
  }
  if (pathname.endsWith(".xml") || pathname.endsWith("feed.json")) {
    return "feed";
  }
  const contentType = (
    response.headers.get("Content-Type") ?? ""
  ).toLowerCase();
  return resolveMediaContentKind(pathname, contentType);
}

export function extractRefererHost(
  refererHeader: string | null,
  currentHost: string,
): string {
  if (!refererHeader) {
    return "direct";
  }
  try {
    const refHost = new globalThis.URL(refererHeader).hostname.toLowerCase();
    if (!refHost) {
      return "direct";
    }
    return refHost === currentHost ? "self" : refHost.slice(0, 96);
  } catch {
    return "direct";
  }
}

export function sanitizeUtm(value: string | null, maxLen: number): string {
  if (!value) {
    return "";
  }
  return value
    .toLowerCase()
    .replace(/[^a-z0-9._-]/g, "")
    .slice(0, maxLen);
}

export function extractPrimaryLang(acceptLanguage: string | null): string {
  if (!acceptLanguage) {
    return "";
  }
  const first = (acceptLanguage.split(",")[0] ?? "").split(";")[0] ?? "";
  return first
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9-]/g, "")
    .slice(0, 8);
}

function classifyUserAgent(ua: string): string {
  if (AI_AGENT_UA_RE.test(ua)) {
    return "ai_agent";
  }
  if (SEARCH_BOT_UA_RE.test(ua)) {
    return "search_bot";
  }
  if (FEED_READER_UA_RE.test(ua)) {
    return "feed_reader";
  }
  if (!ua || SCRIPT_UA_RE.test(ua)) {
    return "script";
  }
  return "browser";
}

export function classifyClient(request: Request, contentKind: string): string {
  if (contentKind === "markdown" || contentKind === "llms") {
    return "ai_agent";
  }
  const ua = (request.headers.get("User-Agent") ?? "").toLowerCase();
  return classifyUserAgent(ua);
}

function buildDataPoint(
  request: EdgeMiddlewareRequest,
  response: Response,
  url: URL,
): AnalyticsEngineDataPoint {
  const hostname = url.hostname.toLowerCase().slice(0, 96);
  const pathname = url.pathname.slice(0, 160);
  const contentKind = resolveContentKind(pathname, response);
  const country = String(request.cf?.country ?? "XX").slice(0, 8);
  const colo = String(request.cf?.colo ?? "UNK").slice(0, 16);
  const refererHost = extractRefererHost(
    request.headers.get("Referer"),
    hostname,
  );
  const utmSource = sanitizeUtm(url.searchParams.get("utm_source"), 48);
  const utmMedium = sanitizeUtm(url.searchParams.get("utm_medium"), 48);
  const utmCampaign = sanitizeUtm(url.searchParams.get("utm_campaign"), 64);
  const lang = extractPrimaryLang(request.headers.get("Accept-Language"));
  const clientClass = classifyClient(request, contentKind);
  const isValidPageview =
    request.method === "GET" &&
    response.status === 200 &&
    (contentKind === "html" || contentKind === "markdown")
      ? 1
      : 0;

  return {
    indexes: [hostname],
    blobs: [
      hostname,
      pathname,
      contentKind,
      country,
      colo,
      refererHost,
      utmSource,
      utmMedium,
      utmCampaign,
      lang,
      clientClass,
      request.method,
    ],
    doubles: [response.status, isValidPageview],
  };
}

export function recordEdgeMetric(
  request: EdgeMiddlewareRequest,
  response: Response,
  env?: EdgeAnalyticsEnv,
): void {
  if (request.method !== "GET" && request.method !== "HEAD") {
    return;
  }
  const binding = env?.WEBS_ANALYTICS;
  if (!binding || typeof binding.writeDataPoint !== "function") {
    return;
  }
  try {
    const url = new globalThis.URL(request.url);
    if (isPreviewHostname(url.hostname)) {
      return;
    }
    binding.writeDataPoint(buildDataPoint(request, response, url));
  } catch {
    // Fail-open telemetry: never block or break HTTP responses
  }
}

export async function onRequest(
  context: EdgeMiddlewareContext,
): Promise<Response> {
  const response = await context.next();
  recordEdgeMetric(context.request, response, context.env);
  return response;
}
