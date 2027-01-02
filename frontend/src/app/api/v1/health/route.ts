import { randomUUID } from "node:crypto";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

function reply(status: number, requestId: string = randomUUID(), source: "upstream" | "fallback" = "fallback"): Response {
  // Correlate local smoke evidence using only validated/generated UUIDs and fixed values.
  // No URL, credentials, headers (other than request ID), body, or error details.
  console.info(`INF006_HEALTH source=${source} status=${status} request_id=${requestId}`);
  return new Response(null, {
    status,
    headers: { "Cache-Control": "no-store", "X-Request-ID": requestId },
  });
}

function validInternalOrigin(origin: string | undefined): origin is string {
  if (origin === "http://backend:8000") return true;
  // Canonical explicit loopback port only; avoid URL normalization and implicit ports.
  const match = origin?.match(/^http:\/\/127\.0\.0\.1:([1-9][0-9]{0,4})$/);
  return match !== undefined && match !== null && match[0] === origin && Number(match[1]) <= 65535;
}

async function hasEmptyBody(response: Response): Promise<boolean> {
  if (!response.body) return true;
  const reader = response.body.getReader();
  try {
    // Never concatenate or retain a potentially large response. Reject the first byte.
    while (true) {
      const { done, value } = await reader.read();
      if (done) return true;
      if (value.byteLength !== 0) return false;
    }
  } finally {
    reader.releaseLock();
  }
}

export async function GET(): Promise<Response> {
  // Runtime only. No user-controlled address, query, credentials, or headers.
  // Loopback is allowed for standalone local verification; Compose uses backend:8000.
  const origin = process.env.BACKEND_INTERNAL_ORIGIN;
  if (!validInternalOrigin(origin)) {
    return reply(503);
  }
  const controller = new AbortController();
  try {
    const upstream = await fetch(origin + "/api/v1/health", {
      cache: "no-store",
      redirect: "manual",
      signal: AbortSignal.any([controller.signal, AbortSignal.timeout(4500)]),
    });
    const requestId = upstream.headers.get("x-request-id");
    if (
      (upstream.status !== 200 && upstream.status !== 503) ||
      upstream.headers.get("cache-control") !== "no-store" ||
      upstream.headers.has("set-cookie") ||
      !requestId ||
      !uuid.test(requestId) ||
      !(await hasEmptyBody(upstream))
    ) {
      return reply(503);
    }
    return reply(upstream.status, requestId, "upstream");
  } catch {
    return reply(503);
  } finally {
    // Abort unread or rejected upstream streams, also when headers were invalid.
    controller.abort();
  }
}
