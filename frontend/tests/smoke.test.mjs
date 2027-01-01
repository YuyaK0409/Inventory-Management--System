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
  const response = await fetch(baseUrl + "/", { signal: AbortSignal.timeout(15000) });
  assert.equal(response.status, 200);
  assert.match(await response.text(), /在庫・受発注管理システム/);
});

test("backend readiness is not simulated by the frontend", async () => {
  const response = await fetch(baseUrl + "/api/v1/health", {
    redirect: "manual",
    signal: AbortSignal.timeout(15000),
  });
  assert.equal(response.status, 404);
});
