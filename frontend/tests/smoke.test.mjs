import assert from "node:assert/strict";
import { test } from "node:test";

const baseUrl = "http://127.0.0.1:3000";

test("frontend health is HTTP 200 with no body or session cookie", async () => {
  const response = await fetch(baseUrl + "/health", {
    redirect: "manual",
    signal: AbortSignal.timeout(15000),
  });
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("cache-control"), "no-store");
  assert.equal(response.headers.get("set-cookie"), null);
  assert.equal(await response.text(), "");
});

test("root renders the foundation screen", async () => {
  const response = await fetch(baseUrl + "/", {
    redirect: "manual",
    signal: AbortSignal.timeout(15000),
  });
  assert.equal(response.status, 200);
  assert.match(response.headers.get("content-type") ?? "", /^text\/html(?:;|$)/i);

  // Check the server-rendered main content, not the document title.
  const html = await response.text();
  const main = html.match(/<main(?:\s[^>]*)?>([\s\S]*?)<\/main>/i);
  assert.ok(main, "main content is missing");
  assert.match(main[1], /<h1>在庫・受発注管理システム<\/h1>/);
  assert.match(main[1], /<p>開発基盤の確認画面です。業務機能はまだ利用できません。<\/p>/);
});

test("standalone frontend fails closed without a backend", async () => {
  const response = await fetch(baseUrl + "/api/v1/health", {
    redirect: "manual",
    signal: AbortSignal.timeout(15000),
  });
  assert.equal(response.status, 503);
  assert.equal(response.headers.get("cache-control"), "no-store");
  assert.equal(response.headers.get("set-cookie"), null);
  assert.match(response.headers.get("x-request-id") ?? "", /^[0-9a-f-]{36}$/i);
  assert.equal(await response.text(), "");
});
