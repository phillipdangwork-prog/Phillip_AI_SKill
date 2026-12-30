/**
 * Cloudflare Pages Function: /functions/api/capi.js -> POST /api/capi
 *
 * Receives browser bridge-page events and forwards them server-side to Meta
 * Conversions API (Graph API v21.0+) with shared event_id deduplication and
 * server-side EMQ enrichment (CF-Connecting-IP, User-Agent, country, SHA-256).
 *
 * Required Cloudflare Pages Environment Variables:
 *   - META_PIXEL_ID           (Plaintext)
 *   - META_CAPI_ACCESS_TOKEN  (Secret / Encrypted)
 * Optional:
 *   - META_TEST_EVENT_CODE    (Plaintext - remove before going live!)
 *   - ALLOWED_ORIGINS         (Comma-separated origins, e.g. https://deal.example.com)
 *   - META_GRAPH_VERSION      (Default: v21.0)
 */

const ALLOWED_EVENTS = new Set([
  "PageView",
  "ViewContent",
  "InitiateCheckout",
  "Lead",
  "OutboundClick_Shopee",
]);

const SHA256_HEX_RE = /^[a-f0-9]{64}$/;

async function sha256Hex(value) {
  const str = String(value || "").trim().toLowerCase();
  if (!str) return undefined;
  if (SHA256_HEX_RE.test(str)) return str;
  const bytes = new TextEncoder().encode(str);
  const hashBuffer = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(hashBuffer))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function normalizePhoneVN(raw) {
  let digits = String(raw || "").replace(/\D+/g, "");
  if (!digits) return "";
  if (digits.startsWith("0") && digits.length >= 9) {
    digits = "84" + digits.slice(1);
  }
  return digits.length >= 9 ? digits : "";
}

function isOriginAllowed(request, env) {
  const origin = request.headers.get("Origin");
  if (!origin) return true; // Same-origin sendBeacon or non-CORS request
  const url = new URL(request.url);
  if (origin === url.origin) return true;

  const allowedRaw = (env.ALLOWED_ORIGINS || "").trim();
  if (!allowedRaw) return false;
  const allowedList = allowedRaw
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
  return allowedList.includes(origin);
}

function corsHeaders(request) {
  const origin = request.headers.get("Origin");
  const headers = {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
  };
  if (origin) {
    headers["Access-Control-Allow-Origin"] = origin;
    headers["Access-Control-Allow-Methods"] = "POST, OPTIONS";
    headers["Access-Control-Allow-Headers"] = "Content-Type";
    headers["Vary"] = "Origin";
  }
  return headers;
}

export async function onRequestOptions({ request, env }) {
  if (!isOriginAllowed(request, env)) {
    return new Response(null, { status: 403 });
  }
  return new Response(null, { status: 204, headers: corsHeaders(request) });
}

export async function onRequestPost({ request, env }) {
  const headers = corsHeaders(request);

  if (!isOriginAllowed(request, env)) {
    return new Response(JSON.stringify({ ok: false, error: "origin_not_allowed" }), {
      status: 403,
      headers,
    });
  }

  const pixelId = (env.META_PIXEL_ID || "").trim();
  const accessToken = (env.META_CAPI_ACCESS_TOKEN || "").trim();
  if (!pixelId || !accessToken) {
    return new Response(JSON.stringify({ ok: false, error: "capi_not_configured" }), {
      status: 503,
      headers,
    });
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return new Response(JSON.stringify({ ok: false, error: "invalid_json" }), {
      status: 400,
      headers,
    });
  }

  const eventName = String(body.event_name || "").trim();
  const eventId = String(body.event_id || "").trim().slice(0, 128);
  if (!ALLOWED_EVENTS.has(eventName) || !eventId) {
    return new Response(JSON.stringify({ ok: false, error: "invalid_event" }), {
      status: 400,
      headers,
    });
  }

  const clientIp =
    request.headers.get("CF-Connecting-IP") ||
    (request.headers.get("X-Forwarded-For") || "").split(",")[0].trim() ||
    undefined;
  const clientUserAgent = request.headers.get("User-Agent") || undefined;
  const cfCountry = request.cf && request.cf.country ? String(request.cf.country).toLowerCase() : "";

  const incomingUser = body.user_data && typeof body.user_data === "object" ? body.user_data : {};
  const userData = {};

  if (clientIp) userData.client_ip_address = clientIp;
  if (clientUserAgent) userData.client_user_agent = clientUserAgent;
  if (incomingUser.fbp) userData.fbp = String(incomingUser.fbp).trim();
  if (incomingUser.fbc) userData.fbc = String(incomingUser.fbc).trim();

  if (incomingUser.external_id) {
    const hashedExt = await sha256Hex(incomingUser.external_id);
    if (hashedExt) userData.external_id = [hashedExt];
  }
  if (cfCountry && cfCountry !== "xx") {
    const hashedCountry = await sha256Hex(cfCountry);
    if (hashedCountry) userData.country = [hashedCountry];
  }
  if (incomingUser.em) {
    const hashedEm = await sha256Hex(incomingUser.em);
    if (hashedEm) userData.em = [hashedEm];
  }
  if (incomingUser.ph) {
    const rawPh = SHA256_HEX_RE.test(String(incomingUser.ph).trim())
      ? String(incomingUser.ph).trim()
      : normalizePhoneVN(incomingUser.ph);
    const hashedPh = await sha256Hex(rawPh);
    if (hashedPh) userData.ph = [hashedPh];
  }

  const nowSec = Math.floor(Date.now() / 1000);
  const rawEventTime = Number(body.event_time) || nowSec;
  // Meta rejects events > 7 days old or in the future; clamp safely around now
  const eventTime = Math.abs(nowSec - rawEventTime) <= 3600 ? Math.floor(rawEventTime) : nowSec;

  const eventPayload = {
    event_name: eventName,
    event_time: eventTime,
    event_id: eventId,
    action_source: "website",
    event_source_url: String(body.event_source_url || request.headers.get("Referer") || "").slice(0, 2000),
    user_data: userData,
  };

  if (body.custom_data && typeof body.custom_data === "object") {
    eventPayload.custom_data = body.custom_data;
  }

  const metaBody = { data: [eventPayload] };
  const testEventCode = (env.META_TEST_EVENT_CODE || "").trim();
  if (testEventCode) {
    metaBody.test_event_code = testEventCode;
  }

  const graphVersion = (env.META_GRAPH_VERSION || "v21.0").trim();
  const endpoint = `https://graph.facebook.com/${encodeURIComponent(graphVersion)}/${encodeURIComponent(
    pixelId
  )}/events?access_token=${encodeURIComponent(accessToken)}`;

  try {
    const metaResp = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(metaBody),
    });
    const metaJson = await metaResp.json().catch(() => ({}));

    if (!metaResp.ok) {
      return new Response(
        JSON.stringify({
          ok: false,
          event_id: eventId,
          status: metaResp.status,
          error: (metaJson.error && metaJson.error.message) || "meta_capi_error",
        }),
        { status: 502, headers }
      );
    }

    return new Response(
      JSON.stringify({
        ok: true,
        event_id: eventId,
        events_received: metaJson.events_received || 1,
      }),
      { status: 200, headers }
    );
  } catch {
    return new Response(JSON.stringify({ ok: false, event_id: eventId, error: "network_error" }), {
      status: 502,
      headers,
    });
  }
}
