// cuankit API - Cloudflare Worker
import { generate, makeRng, checkNik, checkPhone, parseNik, PROVINCE_CODES } from "./cuankit.js";

const MAX_COUNT = 100;

const CORS = {
  "access-control-allow-origin": "*",
  "access-control-allow-headers": "content-type, x-api-key",
  "access-control-allow-methods": "GET, POST, OPTIONS",
};

function json(body, status = 200) {
  return new Response(JSON.stringify(body, null, 2), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", ...CORS },
  });
}
function fail(message, status = 400, extra = {}) {
  return json({ ok: false, error: message, ...extra }, status);
}
function text(body, status = 200) {
  return new Response(body, { status, headers: { "content-type": "text/plain; charset=utf-8", ...CORS } });
}

function authorized(request, env) {
  const raw = env?.CUANKIT_KEYS;
  if (!raw) return true; // belum dikunci
  const keys = String(raw).split(",").map((k) => k.trim()).filter(Boolean);
  if (!keys.length) return true;
  const given = request.headers.get("x-api-key") || "";
  return keys.includes(given);
}

function parseCount(url) {
  const raw = url.searchParams.get("count") ?? url.searchParams.get("n") ?? "1";
  const n = Number(raw);
  if (!Number.isInteger(n) || n < 1) throw new Error("count harus bilangan bulat >= 1");
  if (n > MAX_COUNT) throw new Error(`count maksimal ${MAX_COUNT} per permintaan`);
  return n;
}

function nikOpts(url) {
  const o = {};
  const prov = url.searchParams.get("province");
  if (prov !== null && prov !== "") {
    const p = Number(prov);
    if (!PROVINCE_CODES[p]) throw new Error(`kode provinsi tidak dikenal: ${prov}`);
    o.province = p;
  }
  const g = (url.searchParams.get("gender") ?? url.searchParams.get("jenis_kelamin") ?? "").toLowerCase();
  if (g === "f" || g === "p" || g === "perempuan" || g === "female") o.female = true;
  if (g === "m" || g === "l" || g === "laki-laki" || g === "male") o.female = false;
  const serial = url.searchParams.get("serial");
  if (serial !== null && serial !== "") o.serial = Number(serial);
  return o;
}

const HOME = `cuankit API v1

  GET  /v1/nik?count=1&province=32&gender=f&seed=1
  GET  /v1/phone?count=1&seed=1
  GET  /v1/nama?count=1&seed=1
  GET  /v1/validate?kind=nik&value=3212341708950001
  POST /v1/validate   {"kind":"nik","value":"3212341708950001"}
  GET  /health
  GET  /provinces

count maksimal ${MAX_COUNT} per permintaan. Hasil deterministik bila memakai seed.
Pakai header "x-api-key" bila API key diaktifkan.
`;

export async function handle(request, env = {}) {
  const url = new URL(request.url);
  const path = url.pathname.replace(/\/+$/, "") || "/";

  if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  // HEAD diperlakukan seperti GET (body dibuang oleh runtime); cek kesehatan memakai HEAD
  const method = request.method === "HEAD" ? "GET" : request.method;
  if (path === "/" && method === "GET") return text(HOME);
  if (path === "/health") return json({ ok: true, service: "cuankit-api" });

  if (method === "GET" && !authorized(request, env)) {
    return fail("API key tidak valid. Kirim header x-api-key.", 401);
  }

  try {
    if (path === "/provinces" && method === "GET") {
      return json({ ok: true, data: PROVINCE_CODES });
    }

    const gen = path.match(/^\/v1\/(nik|phone|nama)$/);
    if (gen && method === "GET") {
      const kind = gen[1];
      const count = parseCount(url);
      const seed = url.searchParams.get("seed") ?? undefined;
      const opts = kind === "nik" ? nikOpts(url) : {};
      const data = generate(kind, count, seed, opts);
      return json({ ok: true, kind, count: data.length, data, meta: { seed: seed ?? null, max_count: MAX_COUNT } });
    }

    if (path === "/v1/validate") {
      let kind, value;
      if (method === "GET") {
        kind = url.searchParams.get("kind");
        value = url.searchParams.get("value") ?? "";
      } else if (request.method === "POST") {
        const body = await request.json().catch(() => null);
        if (!body || typeof body !== "object") return fail("body harus JSON: {\"kind\":\"nik\",\"value\":\"...\"}");
        kind = body.kind;
        value = String(body.value ?? "");
      } else {
        return fail("method tidak didukung (GET/POST)", 405);
      }
      if (kind !== "nik" && kind !== "phone") return fail("kind harus 'nik' atau 'phone'");
      const errors = kind === "nik" ? checkNik(value) : checkPhone(value);
      const info = kind === "nik" && !errors.length ? parseNik(value) : null;
      return json({ ok: true, valid: errors.length === 0, kind, errors, info });
    }

    return fail("endpoint tidak ditemukan. Lihat GET /", 404);
  } catch (err) {
    return fail(err?.message ?? "kesalahan server", 400);
  }
}

export default {
  fetch: (request, env) => handle(request, env),
};
