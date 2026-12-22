import test from "node:test";
import assert from "node:assert/strict";
import { handle } from "../src/index.js";
import { generate, checkNik, parseNik, makeRng, genNik, genPhone, checkPhone } from "../src/cuankit.js";

const call = (path, init = {}, env = {}) => handle(new Request(`https://cuankit.test${path}`, init), env);

test("200 NIK yang di-generate selalu valid", () => {
  const rng = makeRng("42");
  for (let i = 0; i < 200; i++) {
    const nik = genNik(rng);
    assert.equal(nik.length, 16);
    assert.deepEqual(checkNik(nik), [], nik);
  }
});

test("encoding perempuan (+40) dan parse", () => {
  const nik = genNik(makeRng(1), { birthDate: { year: 1995, month: 8, day: 17 }, female: true, province: 32, serial: 7 });
  assert.equal(nik.slice(6, 8), "57");
  assert.deepEqual(checkNik(nik), []);
  const info = parseNik(nik);
  assert.equal(info.jenis_kelamin, "P");
  assert.equal(info.provinsi, "Jawa Barat");
});

test("NIK salah ditolak dengan alasan", () => {
  assert.ok(checkNik("9912341708950001").some((e) => e.includes("provinsi")));
  assert.ok(checkNik("3212343102950001").some((e) => e.includes("tanggal")));
  assert.ok(checkNik("3212341708950000").some((e) => e.includes("urut")));
  assert.ok(checkNik("12345").length);
  assert.ok(checkNik("32ab341708950001").length);
});

test("nomor HP valid & tidak valid", () => {
  const rng = makeRng("7");
  for (let i = 0; i < 200; i++) {
    const p = genPhone(rng);
    assert.deepEqual(checkPhone(p), [], p);
  }
  assert.deepEqual(checkPhone("+62812-3456-7890"), []);
  assert.ok(checkPhone("0812345").length);
  assert.ok(checkPhone("0712345678").length);
  assert.ok(checkPhone("084112345678").some((e) => e.includes("prefix")));
});

test("GET /v1/nik mengembalikan data valid dan deterministik", async () => {
  const a = await call("/v1/nik?count=3&seed=5");
  const b = await call("/v1/nik?count=3&seed=5");
  assert.equal(a.status, 200);
  const ja = await a.json();
  const jb = await b.json();
  assert.deepEqual(ja, jb);
  assert.equal(ja.ok, true);
  assert.equal(ja.count, 3);
  for (const nik of ja.data) assert.deepEqual(checkNik(nik), []);
});

test("filter province & gender", async () => {
  const r = await call("/v1/nik?count=5&province=33&gender=f&seed=3");
  const j = await r.json();
  for (const nik of j.data) {
    assert.equal(nik.slice(0, 2), "33");
    assert.ok(Number(nik.slice(6, 8)) > 40);
  }
});

test("count divalidasi", async () => {
  assert.equal((await call("/v1/nik?count=0")).status, 400);
  assert.equal((await call("/v1/nik?count=101")).status, 400);
  assert.equal((await call("/v1/nik?province=99")).status, 400);
});

test("GET /v1/phone, /v1/nama, /provinces, /health", async () => {
  const p = await (await call("/v1/phone?count=2&seed=1")).json();
  assert.equal(p.count, 2);
  for (const x of p.data) assert.deepEqual(checkPhone(x), []);

  const n = await (await call("/v1/nama?count=2&seed=1")).json();
  assert.equal(n.count, 2);

  const prov = await (await call("/provinces")).json();
  assert.equal(prov.data["32"], "Jawa Barat");

  const h = await call("/health");
  assert.equal(h.status, 200);
});

test("validate GET & POST", async () => {
  const g = await (await call("/v1/validate?kind=nik&value=3212341708950001")).json();
  assert.equal(g.valid, true);
  assert.equal(g.info.provinsi, "Jawa Barat");

  const p = await (await call("/v1/validate", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ kind: "phone", value: "081234567890" }),
  })).json();
  assert.equal(p.valid, true);

  const bad = await (await call("/v1/validate?kind=nik&value=9912341708950001")).json();
  assert.equal(bad.valid, false);
  assert.ok(bad.errors.length);
});

test("API key aktif bila CUANKIT_KEYS diisi", async () => {
  const env = { CUANKIT_KEYS: "rahasia1,rahasia2" };
  assert.equal((await call("/v1/nik?count=1", {}, env)).status, 401);
  assert.equal((await call("/v1/nik?count=1", { headers: { "x-api-key": "rahasia2" } }, env)).status, 200);
  assert.equal((await call("/health", {}, env)).status, 200);
});

test("HEAD diperlakukan seperti GET", async () => {
  const r = await call("/v1/nik?count=1&seed=1", { method: "HEAD" });
  assert.equal(r.status, 200);
  assert.equal(r.headers.get("content-type").includes("json"), true);
  const h = await call("/health", { method: "HEAD" });
  assert.equal(h.status, 200);
});

test("CORS preflight & 404", async () => {
  const o = await call("/v1/nik", { method: "OPTIONS" });
  assert.equal(o.status, 204);
  assert.equal(o.headers.get("access-control-allow-origin"), "*");
  assert.equal((await call("/tidak-ada")).status, 404);
});

test("generate() dedupe dan jenis tak dikenal", async () => {
  const arr = generate("nik", 20, 1);
  assert.equal(new Set(arr).size, 20);
  assert.throws(() => generate("npwp", 1, 1), /tidak dikenal/);
});
