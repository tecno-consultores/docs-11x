// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Tecno Consultores
// REQ-058, REQ-059, REQ-060: Unit tests for Cloudflare Pages Edge Analytics Middleware

import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  classifyClient,
  extractPrimaryLang,
  extractRefererHost,
  isPreviewHostname,
  onRequest,
  recordEdgeMetric,
  resolveContentKind,
  sanitizeUtm,
  type AnalyticsEngineDataPoint,
  type EdgeMiddlewareRequest,
} from "../../functions/_middleware.ts";

describe("REQ-058 & REQ-059: Edge Analytics Middleware (WEBS_ANALYTICS -> webs_telemetry)", () => {
  it("REQ-058: records HTML GET visits with UTM sanitization, Referer, geo, and zero non-UTM query leakage", async () => {
    const points: AnalyticsEngineDataPoint[] = [];
    const req = new Request(
      "https://docs-11x.tecnoconsultores.net/qa-11x/quickstart/?utm_source=TecnoConsultores&utm_medium=Docs_Nav&utm_campaign=Evergreen-11X&secret_token=private123",
      {
        headers: {
          Accept: "text/html",
          "Accept-Language": "es-VE,es;q=0.9",
          Referer: "https://ops-11x.tecnoconsultores.net/updates/",
          "User-Agent": "Mozilla/5.0 Chrome/131.0",
        },
      },
    ) as EdgeMiddlewareRequest;
    req.cf = { country: "VE", colo: "MIA" };

    const res = await onRequest({
      request: req,
      env: {
        WEBS_ANALYTICS: {
          writeDataPoint: (dp: AnalyticsEngineDataPoint) => points.push(dp),
        },
      },
      next: async () =>
        new Response("<html><body>ok</body></html>", {
          status: 200,
          headers: { "Content-Type": "text/html; charset=utf-8" },
        }),
    });

    assert.equal(res.status, 200);
    assert.equal(points.length, 1);
    assert.deepEqual(points[0]?.indexes, ["docs-11x.tecnoconsultores.net"]);
    assert.deepEqual(points[0]?.blobs, [
      "docs-11x.tecnoconsultores.net",
      "/qa-11x/quickstart/",
      "html",
      "VE",
      "MIA",
      "ops-11x.tecnoconsultores.net",
      "tecnoconsultores",
      "docs_nav",
      "evergreen-11x",
      "es-ve",
      "browser",
      "GET",
    ]);
    assert.deepEqual(points[0]?.doubles, [200, 1]);
    assert.equal(JSON.stringify(points[0]).includes("private123"), false);
    assert.equal(JSON.stringify(points[0]).includes("Mozilla/5.0"), false);
  });

  it("REQ-058: classifies llms.txt, markdown, and HEAD requests with exact isValidPageview semantics", async () => {
    const points: AnalyticsEngineDataPoint[] = [];
    const env = {
      WEBS_ANALYTICS: {
        writeDataPoint: (dp: AnalyticsEngineDataPoint) => points.push(dp),
      },
    };

    await onRequest({
      request: new Request("https://docs-11x.tecnoconsultores.net/llms.txt", {
        headers: { "User-Agent": "ClaudeBot/1.0" },
      }) as EdgeMiddlewareRequest,
      env,
      next: async () =>
        new Response("# docs-11x", {
          status: 200,
          headers: { "Content-Type": "text/plain; charset=utf-8" },
        }),
    });

    await onRequest({
      request: new Request(
        "https://docs-11x.tecnoconsultores.net/qa-11x/index.md",
      ) as EdgeMiddlewareRequest,
      env,
      next: async () =>
        new Response("# QA-11X", {
          status: 200,
          headers: { "Content-Type": "text/markdown; charset=utf-8" },
        }),
    });

    await onRequest({
      request: new Request("https://docs-11x.tecnoconsultores.net/", {
        method: "HEAD",
        headers: { "User-Agent": "Mozilla/5.0" },
      }) as EdgeMiddlewareRequest,
      env,
      next: async () =>
        new Response(null, {
          status: 200,
          headers: { "Content-Type": "text/html" },
        }),
    });

    assert.equal(points.length, 3);
    assert.equal(points[0]?.blobs?.[2], "llms");
    assert.equal(points[0]?.blobs?.[3], "XX");
    assert.equal(points[0]?.blobs?.[4], "UNK");
    assert.equal(points[0]?.blobs?.[10], "ai_agent");
    assert.deepEqual(points[0]?.doubles, [200, 0]);

    assert.equal(points[1]?.blobs?.[2], "markdown");
    assert.equal(points[1]?.blobs?.[10], "ai_agent");
    assert.deepEqual(points[1]?.doubles, [200, 1]);

    assert.equal(points[2]?.blobs?.[11], "HEAD");
    assert.deepEqual(points[2]?.doubles, [200, 0]);
  });

  it("REQ-059: skips *.pages.dev previews, non-GET/HEAD methods, missing bindings, and fails open on errors", async () => {
    const points: AnalyticsEngineDataPoint[] = [];
    const env = {
      WEBS_ANALYTICS: {
        writeDataPoint: (dp: AnalyticsEngineDataPoint) => points.push(dp),
      },
    };

    await onRequest({
      request: new Request(
        "https://preview.docs-11x.pages.dev/",
      ) as EdgeMiddlewareRequest,
      env,
      next: async () =>
        new Response("ok", {
          status: 200,
          headers: { "Content-Type": "text/html" },
        }),
    });

    await onRequest({
      request: new Request("https://docs-11x.tecnoconsultores.net/", {
        method: "POST",
      }) as EdgeMiddlewareRequest,
      env,
      next: async () => new Response("created", { status: 201 }),
    });

    assert.equal(points.length, 0);

    const okNoBinding = await onRequest({
      request: new Request(
        "https://docs-11x.tecnoconsultores.net/",
      ) as EdgeMiddlewareRequest,
      env: undefined,
      next: async () =>
        new Response("ok", {
          status: 200,
          headers: { "Content-Type": "text/html" },
        }),
    });
    assert.equal(okNoBinding.status, 200);

    let throwCalls = 0;
    const okThrowing = await onRequest({
      request: new Request(
        "https://docs-11x.tecnoconsultores.net/",
      ) as EdgeMiddlewareRequest,
      env: {
        WEBS_ANALYTICS: {
          writeDataPoint: () => {
            throwCalls += 1;
            throw new Error("analytics engine unavailable");
          },
        },
      },
      next: async () =>
        new Response("ok", {
          status: 200,
          headers: { "Content-Type": "text/html" },
        }),
    });
    assert.equal(okThrowing.status, 200);
    assert.equal(throwCalls, 1);

    // Non-callable binding fails open safely
    recordEdgeMetric(
      new Request(
        "https://docs-11x.tecnoconsultores.net/",
      ) as EdgeMiddlewareRequest,
      new Response("ok", { status: 200 }),
      {
        WEBS_ANALYTICS: {} as unknown as {
          writeDataPoint: (point: AnalyticsEngineDataPoint) => void;
        },
      },
    );
  });

  it("REQ-058 & REQ-060: covers all helper classification, referer, language, UTM, and content_kind branches", () => {
    assert.equal(isPreviewHostname("abc.docs-11x.pages.dev"), true);
    assert.equal(isPreviewHostname("docs-11x.tecnoconsultores.net"), false);

    assert.equal(
      extractRefererHost(null, "docs-11x.tecnoconsultores.net"),
      "direct",
    );
    assert.equal(
      extractRefererHost("not-a-url", "docs-11x.tecnoconsultores.net"),
      "direct",
    );
    assert.equal(
      extractRefererHost(
        "mailto:user@example.com",
        "docs-11x.tecnoconsultores.net",
      ),
      "direct",
    );
    assert.equal(
      extractRefererHost(
        "https://docs-11x.tecnoconsultores.net/es/",
        "docs-11x.tecnoconsultores.net",
      ),
      "self",
    );
    assert.equal(
      extractRefererHost(
        "https://qa-11x.tecnoconsultores.net/",
        "docs-11x.tecnoconsultores.net",
      ),
      "qa-11x.tecnoconsultores.net",
    );

    assert.equal(sanitizeUtm(null, 48), "");
    assert.equal(sanitizeUtm("Test!@#_1.2-ok", 48), "test_1.2-ok");
    assert.equal(sanitizeUtm("a".repeat(80), 48).length, 48);

    assert.equal(extractPrimaryLang(null), "");
    assert.equal(extractPrimaryLang("en-US,en;q=0.8"), "en-us");
    assert.equal(extractPrimaryLang(";q=0.5"), "");

    assert.equal(
      resolveContentKind("/a", new Response(null, { status: 301 })),
      "redirect",
    );
    assert.equal(
      resolveContentKind("/a", new Response(null, { status: 404 })),
      "not_found",
    );
    assert.equal(
      resolveContentKind("/a", new Response(null, { status: 410 })),
      "not_found",
    );
    assert.equal(
      resolveContentKind("/llms-full.txt", new Response("ok", { status: 200 })),
      "llms",
    );
    assert.equal(
      resolveContentKind("/rss.xml", new Response("<rss/>", { status: 200 })),
      "feed",
    );
    assert.equal(
      resolveContentKind("/feed.json", new Response("{}", { status: 200 })),
      "feed",
    );
    assert.equal(
      resolveContentKind(
        "/qa-11x/index.md",
        new Response("# md", { status: 200 }),
      ),
      "markdown",
    );
    assert.equal(
      resolveContentKind(
        "/data.bin",
        new Response("bin", {
          status: 200,
          headers: { "Content-Type": "application/octet-stream" },
        }),
      ),
      "other",
    );
    assert.equal(
      resolveContentKind("/no-ct", new Response("bin", { status: 200 })),
      "other",
    );

    assert.equal(
      classifyClient(
        new Request("https://docs-11x.tecnoconsultores.net/"),
        "markdown",
      ),
      "ai_agent",
    );
    assert.equal(
      classifyClient(
        new Request("https://docs-11x.tecnoconsultores.net/", {
          headers: { "User-Agent": "GPTBot/1.0" },
        }),
        "html",
      ),
      "ai_agent",
    );
    assert.equal(
      classifyClient(
        new Request("https://docs-11x.tecnoconsultores.net/", {
          headers: { "User-Agent": "Googlebot/2.1" },
        }),
        "html",
      ),
      "search_bot",
    );
    assert.equal(
      classifyClient(
        new Request("https://docs-11x.tecnoconsultores.net/", {
          headers: { "User-Agent": "Feedly/1.0" },
        }),
        "html",
      ),
      "feed_reader",
    );
    assert.equal(
      classifyClient(
        new Request("https://docs-11x.tecnoconsultores.net/", {
          headers: { "User-Agent": "curl/8.5.0" },
        }),
        "html",
      ),
      "script",
    );
    assert.equal(
      classifyClient(
        new Request("https://docs-11x.tecnoconsultores.net/"),
        "html",
      ),
      "script",
    );
  });
});
