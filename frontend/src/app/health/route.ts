export const dynamic = "force-dynamic";

// Frontend process only. Backend and DB readiness have separate checks.
export function GET(): Response {
  return new Response(null, {
    status: 200,
    headers: { "Cache-Control": "no-store" },
  });
}
