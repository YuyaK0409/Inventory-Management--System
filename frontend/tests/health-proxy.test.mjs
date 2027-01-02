import assert from "node:assert/strict";
import { createServer } from "node:http";
import { test } from "node:test";
import { GET } from "../src/app/api/v1/health/route.ts";

// Synthetic upstream only; the real PostgreSQL + Compose check is separate.
test("runtime health proxy preserves the real upstream path and contract, fails closed", async (t) => {
  const log = t.mock.method(console, "info", () => {});
  const id = "f8a1a715-30b6-4ae8-a3c1-55d630af24de";
  let status = 200;
  let body = "";
  let cookie = false;
  const targets = [];
  const server = createServer((req, res) => {
    targets.push(req.url);
    res.writeHead(status, {
      "Cache-Control": "no-store",
      "X-Request-ID": id,
      ...(cookie ? { "Set-Cookie": "test=1" } : {}),
    });
    res.end(body);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const before = process.env.BACKEND_INTERNAL_ORIGIN;
  try {
    process.env.BACKEND_INTERNAL_ORIGIN = `http://127.0.0.1:${server.address().port}`;
    for (const code of [200, 503]) {
      status = code;
      const response = await GET();
      assert.equal(response.status, code);
      assert.equal(response.headers.get("x-request-id"), id);
      assert.equal(response.headers.get("cache-control"), "no-store");
      assert.equal(response.headers.get("set-cookie"), null);
      assert.equal(await response.text(), "");
      assert.equal(log.mock.calls.at(-1).arguments[0], `INF006_HEALTH source=upstream status=${code} request_id=${id}`);
    }
    status = 200;
    body = "unexpected";
    const rejected = await GET();
    assert.equal(rejected.status, 503);
    const generatedId = rejected.headers.get("x-request-id");
    assert.notEqual(generatedId, id);
    assert.equal(log.mock.calls.at(-1).arguments[0], `INF006_HEALTH source=fallback status=503 request_id=${generatedId}`);
    body = "";
    cookie = true;
    assert.equal((await GET()).status, 503);
    cookie = false;
    status = 302;
    assert.equal((await GET()).status, 503);
    for (const invalid of [
      "", "http://example.invalid:8000", "https://backend:8000",
      "http://backend:8000/", "http://backend:8000?secret=fixture",
      "http://fixture:fixture@backend:8000", "http://127.0.0.1:0",
      "http://127.0.0.1:65536", "http://127.0.0.1:08000",
      "http://127.0.0.1:8000\n",
    ]) {
      process.env.BACKEND_INTERNAL_ORIGIN = invalid;
      const fetchMock = t.mock.method(globalThis, "fetch", () => {
        throw new Error("invalid config must not initiate a request");
      });
      const response = await GET();
      assert.equal(response.status, 503);
      assert.equal(await response.text(), "");
      assert.equal(response.headers.get("cache-control"), "no-store");
      assert.equal(response.headers.get("set-cookie"), null);
      assert.equal(fetchMock.mock.callCount(), 0);
      fetchMock.mock.restore();
      assert.doesNotMatch(log.mock.calls.at(-1).arguments[0], /fixture|https?:/);
    }
    assert.deepEqual(targets, Array(5).fill("/api/v1/health"));
    delete process.env.BACKEND_INTERNAL_ORIGIN;
    assert.equal((await GET()).status, 503);
  } finally {
    if (before === undefined) delete process.env.BACKEND_INTERNAL_ORIGIN;
    else process.env.BACKEND_INTERNAL_ORIGIN = before;
    await new Promise((resolve) => server.close(resolve));
  }
});

test("connection refused produces a generated safe 503", async () => {
  const server = createServer();
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const port = server.address().port;
  await new Promise((resolve) => server.close(resolve));
  const before = process.env.BACKEND_INTERNAL_ORIGIN;
  try {
    process.env.BACKEND_INTERNAL_ORIGIN = `http://127.0.0.1:${port}`;
    const response = await GET();
    assert.equal(response.status, 503);
    assert.match(response.headers.get("x-request-id") ?? "", /^[0-9a-f-]{36}$/i);
    assert.equal(response.headers.get("cache-control"), "no-store");
    assert.equal(response.headers.get("set-cookie"), null);
    assert.equal(await response.text(), "");
  } finally {
    if (before === undefined) delete process.env.BACKEND_INTERNAL_ORIGIN;
    else process.env.BACKEND_INTERNAL_ORIGIN = before;
  }
});

test("stalled upstream times out and generates a safe 503", async () => {
  // Accept the request but never send headers. Real loopback HTTP exercises abort.
  const server = createServer(() => {});
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const before = process.env.BACKEND_INTERNAL_ORIGIN;
  try {
    process.env.BACKEND_INTERNAL_ORIGIN = `http://127.0.0.1:${server.address().port}`;
    const start = performance.now();
    const response = await GET();
    const elapsed = performance.now() - start;
    assert.equal(response.status, 503);
    assert.ok(elapsed >= 4000 && elapsed < 5000, `unexpected timeout: ${elapsed} ms`);
    assert.match(response.headers.get("x-request-id") ?? "", /^[0-9a-f-]{36}$/i);
    assert.equal(response.headers.get("cache-control"), "no-store");
    assert.equal(response.headers.get("set-cookie"), null);
    assert.equal(await response.text(), "");
  } finally {
    if (before === undefined) delete process.env.BACKEND_INTERNAL_ORIGIN;
    else process.env.BACKEND_INTERNAL_ORIGIN = before;
    server.closeAllConnections();
    await new Promise((resolve) => server.close(resolve));
  }
});

test("nonempty or invalid upstream is rejected early and its stream is aborted", async () => {
  const id = "f8a1a715-30b6-4ae8-a3c1-55d630af24de";
  let status = 200;
  let closed;
  const server = createServer((_req, res) => {
    res.on("close", () => closed());
    res.writeHead(status, { "Cache-Control": "no-store", "X-Request-ID": id });
    // Never finish the response: the proxy should reject on the first byte / headers.
    res.write("fixture-not-empty");
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const before = process.env.BACKEND_INTERNAL_ORIGIN;
  try {
    process.env.BACKEND_INTERNAL_ORIGIN = `http://127.0.0.1:${server.address().port}`;
    for (const code of [200, 500]) {
      status = code;
      const streamClosed = new Promise((resolve) => { closed = resolve; });
      const start = performance.now();
      const response = await GET();
      assert.equal(response.status, 503);
      assert.notEqual(response.headers.get("x-request-id"), id);
      assert.equal(response.headers.get("cache-control"), "no-store");
      assert.equal(response.headers.get("set-cookie"), null);
      assert.equal(await response.text(), "");
      assert.ok(performance.now() - start < 3500, "must reject before upstream timeout");
      let timer;
      try {
        await Promise.race([streamClosed, new Promise((_, reject) => {
          timer = setTimeout(() => reject(new Error("upstream stream not aborted")), 2000);
        })]);
      } finally {
        clearTimeout(timer);
      }
    }
  } finally {
    if (before === undefined) delete process.env.BACKEND_INTERNAL_ORIGIN;
    else process.env.BACKEND_INTERNAL_ORIGIN = before;
    server.closeAllConnections();
    await new Promise((resolve) => server.close(resolve));
  }
});
