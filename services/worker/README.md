# cuankit API (Cloudflare Worker)

REST API tipis di atas logika `cuankit`. Jalan di Cloudflare Workers - **free tier 100.000
request/hari**, cukup untuk tahap awal. Tanpa database.

## Endpoint

| Method | Path | Contoh |
|---|---|---|
| GET | `/v1/nik` | `/v1/nik?count=5&province=32&gender=f&seed=1` |
| GET | `/v1/phone` | `/v1/phone?count=5&seed=1` |
| GET | `/v1/nama` | `/v1/nama?count=5&seed=1` |
| GET | `/v1/validate` | `/v1/validate?kind=nik&value=3212341708950001` |
| POST | `/v1/validate` | `{"kind":"nik","value":"3212341708950001"}` |
| GET | `/provinces` | daftar kode provinsi |
| GET | `/health` | cek hidup |

`count` maksimal 100 per permintaan. `seed` bikin hasil deterministik. `gender`: `m`/`l` atau
`f`/`p`. Bila `CUANKIT_KEYS` diisi, wajib header `x-api-key`.

Contoh:

```bash
curl "https://cuankit.anakterubuk.web.id/v1/nik?count=2&province=32&gender=f&seed=1"
```

```json
{
  "ok": true,
  "kind": "nik",
  "count": 2,
  "data": ["3253075105562669", "3223077107934513"],
  "meta": { "seed": "1", "max_count": 100 }
}
```

## Tes lokal

```bash
cd services/worker
npm test          # node --test, tanpa wrangler
```

## Deploy (sekali saja, dari akun Cloudflare kamu)

```bash
cd services/worker
npx wrangler login          # buka browser, izinkan akun Cloudflare
npx wrangler deploy         # upload Worker + ikat custom domain
```

`wrangler.toml` sudah mengikat `cuankit.anakterubuk.web.id` sebagai custom domain (zone
`anakterubuk.web.id` ada di Cloudflare - NS `langston/joselyn.ns.cloudflare.com`). Syaratnya:
zone itu harus berada di **akun Cloudflare yang sama** dengan Worker-nya; kalau beda akun,
pindahkan dulu NS-nya atau pakai URL `cuankit-api.<subdomain-akun>.workers.dev`.
Cloudflare otomatis membuat DNS record + sertifikat HTTPS-nya. Kalau belum mau pakai domain
kustom, hapus blok `routes`.

## Deploy lewat GitHub Actions (tanpa `wrangler login`)

Workflow `.github/workflows/deploy-worker.yml` sudah disiapkan: tiap push yang menyentuh
`services/worker/**` (atau tombol **Run workflow** manual) ia menjalankan tes Worker lalu
`wrangler deploy` memakai secret repo. Sebelum secret diisi, langkah deploy dilewati dan CI
tetap hijau.

1. Cloudflare dashboard -> **My Profile -> API Tokens -> Create Token** -> pilih template
   **Edit Cloudflare Workers** (atau custom: *Account - Workers Scripts: Edit*, *Zone - Workers
   Routes: Edit*, *Account Settings: Read*). Copy token-nya.
2. Ambil **Account ID**: halaman **Workers & Pages** (sidebar kiri) atau URL dashboard
   `dash.cloudflare.com/<account-id>/...`.
3. Di repo GitHub: **Settings -> Secrets and variables -> Actions -> New repository secret**:
   - `CLOUDFLARE_API_TOKEN` = token dari langkah 1
   - `CLOUDFLARE_ACCOUNT_ID` = account id dari langkah 2
4. Push apa saja di `services/worker/` (atau tab **Actions -> Deploy Worker -> Run workflow**).
5. Cek: `curl https://cuankit.anakterubuk.web.id/health` lalu `./scripts/smoke.sh`.

Alternatif tanpa Actions: dashboard Cloudflare **Workers & Pages -> Create -> Import a
repository**, pilih repo ini, root directory `services/worker`, build command kosong, deploy
command `npx wrangler deploy`.

## Mengunci dengan API key

```bash
npx wrangler secret put CUANKIT_KEYS   # isi: key1,key2
```

Setelah itu request tanpa `x-api-key` yang benar dapat `401`. `/` dan `/health` tetap terbuka.

## Belum ada (jangan dikira sudah)

- Rate limit per key / kuota gratis-harian (butuh KV atau Durable Objects kalau mau serius)
- Pembayaran / billing
- Versi Python Worker (sekarang logikanya diporting ke JS, harus dijaga sinkron dengan
  `src/cuankit/*.py`; kalau aturan di Python berubah, ubah di sini juga dan jalankan tes)

## Biaya

| Item | Biaya |
|---|---|
| Workers free tier | $0 - 100.000 req/hari |
| Workers paid (bila lewat) | mulai $5/bulan |
| Custom domain di zone sendiri | $0 |
| Domain `anakterubuk.web.id` | sudah kamu miliki (perpanjang tiap tahun) |
