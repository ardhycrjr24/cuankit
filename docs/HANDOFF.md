# HANDOFF & RENCANA JANGKA PANJANG - cuankit

Dokumen ini ditulis supaya Hermes / kontributor lain bisa mengambil alih proyek tanpa membaca
riwayat chat. Isinya: kondisi sekarang, keputusan yang sudah diambil, langkah berikutnya, dan
hal-hal yang berguna untuk jangka panjang (distribusi, monetisasi, kualitas, legal).

Terakhir diperbarui: v0.1.0 - repo publik **https://github.com/ardhycrjr24/cuankit**
(CI hijau, 8 issue, Discussions aktif, 0 star). Worker **SUDAH live** di
https://cuankit.anakterubuk.web.id (health 200, smoke lulus 2026-12-22).
Kepemilikan: `ardhycrjr24` (akun utama, owner) + `ardhyxtvalor24` (collaborator admin, akun login `gh`).

---

## 1. Apa ini

CLI + library Python untuk membuat dan memvalidasi **data uji Indonesia** yang valid secara
struktur: NIK, nomor HP, nama. Offline, nol dependensi, lisensi MIT.
Ada juga API Cloudflare Worker (`services/worker/`) sebagai rencana layanan berbayar -
**sudah live di Cloudflare (2026-12-22), belum ada yang membayar**.

Cara pakai tercepat:

```bash
cd /opt/data/projects/cuankit
PYTHONPATH=src python -m cuankit nik 3
PYTHONPATH=src python -m cuankit nik 2 --province 32 --female --format json
PYTHONPATH=src python -m cuankit validate nik 3212341708950001
```

Situs: **https://docs.cuankit.anakterubuk.web.id** (GitHub Pages, sumber `docs/index.html` + `docs/CNAME`; juga tayang di https://ardhycrjr24.github.io/cuankit/).

## 2. Peta file

| File | Isi |
|---|---|
| `src/cuankit/generators.py` | `PROVINCE_CODES` (2 digit), `MOBILE_PREFIXES` (4 digit), `gen_nik` / `gen_phone` / `gen_nama`, `generate(kind, n, seed, **opts)` |
| `src/cuankit/validators.py` | `check_nik`, `check_phone` → list error (kosong = valid); `parse(nik)` → provinsi, tanggal lahir, L/P |
| `src/cuankit/formats.py` | `render()` → `lines` / `json` / `csv` / `sql` |
| `src/cuankit/cli.py` | argparse: `nik`, `phone`, `nama`, `validate`, `provinces`; opsi umum `--format`, `--seed`, `--column`, `--table` |
| `tests/test_validators.py` | properti + kasus batas (perempuan +40, 31 Feb, serial 0000, prefix salah) |
| `tests/test_cli.py` | lewat subprocess `python -m cuankit`: determinisme, format, exit code |
| `services/worker/src/cuankit.js` | port logika yang sama ke JS (RNG mulberry32, hash seed) |
| `services/worker/src/index.js` | handler `fetch`: `/v1/nik`, `/v1/phone`, `/v1/nama`, `/v1/validate`, `/provinces`, `/health`, CORS, API key opsional |
| `services/worker/test/api.test.mjs` | 12 tes Worker (`node --test`), tanpa wrangler |
| `services/worker/wrangler.toml` | custom domain `cuankit.anakterubuk.web.id` |
| `services/worker/scripts/smoke.sh` | cek pasca-deploy (6 pemeriksaan) |
| `scripts/publish.sh` | `gh repo create` + push + label + 8 issue + Discussions (belum pernah dijalankan lawan GitHub) |
| `docs/GOOD_FIRST_ISSUES.md` | 8 issue siap buka - isi sama dengan `publish.sh` |
| `docs/ROADMAP.md` | rencana fitur v0.2 → v0.4 |
| `.github/workflows/ci.yml` | pytest di 3.9 / 3.11 / 3.13 + smoke CLI |

Perintah kerja:

```bash
PYTHONPATH=src python -m unittest discover -s tests     # 16 lulus
cd services/worker && node --test test/                  # 12 lulus
pip install -e ".[dev]" && pytest -q                     # cara CI
bash -n scripts/publish.sh                               # cek sintaks
```

## 3. Keputusan yang sudah diambil - jangan diubah tanpa alasan

| Keputusan | Alasan |
|---|---|
| Validasi NIK **struktural**, tanpa checksum | NIK memang tidak punya digit cek resmi; klaim "checksum NIK" yang beredar itu salah. |
| NPWP **belum** diimplementasikan | Sumber komunitas soal digit ke-9 bertentangan (mod-11 vs Luhn). Lebih baik belum ada daripada salah. Sudah jadi issue riset. |
| Kode provinsi 93-96 (Papua Selatan, Tengah, Pegunungan, Barat Daya) perlu diverifikasi | Belum dicocokkan ke dokumen Kemendagri. |
| Prefix HP 4 digit **tanpa** klaim operator | Pemetaan prefix→operator berubah (merger); jangan tambah tabel operator tanpa sumber. |
| `--seed` → RNG deterministik (Python `random.Random`, JS mulberry32) | Snapshot test & CI. Implementasi Python dan JS **tidak** menghasilkan urutan sama; yang wajib sama hanya aturan validitas. |
| Logika Worker diporting ke JS | Tidak bisa memakai paket Python di edge. Harus dijaga sinkron; cek silang dilakukan manual (120 NIK + 120 HP JS lolos validator Python). |
| Domain API `cuankit.anakterubuk.web.id` | Pilihan pemilik. Zone di Cloudflare (NS `langston/joselyn`); custom domain butuh zone di **akun yang sama** dengan Worker. Pemilik memilih web.id, bukan .tech. |
| README tidak memuat model bisnis | README untuk pemakai repo. Jangan taruh "API berbayar/Pro/sponsor" di sana. |
| MIT, nol dependensi runtime | Batas kontribusi rendah, instalasi gampang, tidak ada rantai pasok. |
| Jangan minta token GitHub lewat chat | Pemilik menjalankan `gh auth login` sendiri. Token scope `repo` = akses semua repo. |

## 4. Kondisi terverifikasi (terakhir dicek)

- 16 tes Python lulus (termasuk 500 NIK & 300 HP acak diperiksa valid).
- 12 tes Worker lulus; `smoke.sh` lulus lawan Worker lokal (emulasi `handle()` via Node http).
- 120 NIK + 120 HP dari JS lolos `check_nik` / `check_phone` Python (sinkronitas aturan).
- `pip install -e .` + entry point `cuankit` jalan di venv bersih; `cuankit --version` → 0.1.0.
- Clone dari `cuankit.bundle` di folder terpisah → tes tetap lulus.
- `bash -n scripts/publish.sh` OK; panggilan `gh` belum pernah dijalankan.
- Remote GitHub aktif (`origin` → ardhyxtvalor24/cuankit); `gh` v2.108 di `/opt/data/bin/gh`,
  login tersimpan di `/opt/data/.config/gh/hosts.yml` (token expiring; `gh auth logout` untuk mencabut).
  Tidak ada token/secret Cloudflare di container.

## 5. Langkah berikutnya (urut prioritas)

### P0 - publikasi - **SELESAI sebagian** (2026-12-22)
1. ✅ Repo publik: https://github.com/ardhycrjr24/cuankit - owner `ardhycrjr24` (transfer dari
   `ardhyxtvalor24` selesai 2026-12-22, `ardhyxtvalor24` jadi collaborator admin). `gh` login
   memakai `ardhyxtvalor24` (`/opt/data/.config/gh`, token expiring). Label, 8 issue (#1-#8),
   Discussions aktif. `gh repo edit --enable-discussions` tidak ada di semua versi → pakai
   `gh api -X PATCH repos/... -F has_discussions=true` (sudah ada di `publish.sh`).
   Catatan CI: PR dari kontributor pertama (mis. PR #9 dari `dantebo3010`) butuh klik
   **Approve and run workflows** oleh owner di tab Actions/PR - status `action_required`.
2. ✅ **Deploy API** - live sejak 2026-12-22 lewat workflow `Deploy Worker` (secret
   `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` sudah diisi pemilik, run `faa9025` sukses).
   Verifikasi: `https://cuankit.anakterubuk.web.id/health` -> `{"ok": true}`; `services/worker/scripts/smoke.sh`
   lulus semua (determinisme seed, validate, count=101 -> 400, ngawur -> 404).
   Catatan: Worker sekarang melayani HEAD seperti GET (sebelumnya HEAD -> 404) - perubahan ada di
   commit lokal yang belum di-push.
3. ✅ CI hijau (workflow `CI`: test 3.9 di ubuntu-22.04, 3.11/3.13 di ubuntu-latest, + job `worker`
   node --test). Jangan kembalikan 3.9 ke ubuntu-latest - di sana Python 3.9 tidak tersedia.

### P1 - minggu pertama (butuh repo publik)
4. ✅ **GIF demo** `docs/demo.gif` dibuat `scripts/make_demo_gif.py` (Pillow, output CLI asli;
   474 KB, 860×470). Terpasang di README tepat setelah paragraf pembuka.
5. ⬜ **Rilis PyPI**: `pip install build`, `python -m build`, `twine upload dist/*`; tambah
   `pip install cuankit` + badge di README. Butuh akun/token PyPI pemilik.
6. ✅ **CHANGELOG.md** + tag `v0.1.0` + GitHub Release (2026-12-22).
7. ✅ **CODE_OF_CONDUCT.md** (Contributor Covenant 2.1) + `.github/PULL_REQUEST_TEMPLATE.md`.
8. Kontribusi nyata ke repo lain (validator/faker yang relevan) lalu sebut cuankit di diskusi
   yang relevan. Jangan spam.

### P2 - bulan pertama
9. `cuankit seed --table users --count 100` (roadmap v0.2) - fitur yang paling sering diminta.
10. `cuankit address` (provinsi → kabupaten/kota → kecamatan → kode pos) - butuh dataset
    referensi; pilih yang lisensinya jelas, simpan atribusi.
11. Rate limit per API key pakai KV (`count:<key>:<YYYY-MM-DD>`), kuota gratis harian, 429 bila
    lewat. Belum ada billing - jangan janjikan "berbayar" sebelum ada cara membayar.
12. ✅ **Tes paritas Python↔JS**: `tests/test_parity.py` (skip bila node tidak ada) - 100 NIK +
    100 HP dari JS divalidasi `check_nik`/`check_phone` Python, plus kasus batas ditolak dua
    bahasa. Total tes Python sekarang 21.
13. Playground web statis (GitHub Pages) yang memanggil API `/v1/*` - dokumentasi + magnet star.

### P3 - setelah ada pemakai
14. NPWP 15/16 digit bila riset menemukan sumber kredibel; kalau tidak, tutup issue dengan alasan.
15. `anonymize` (CSV asli → data palsu valid, struktur dipertahankan) - kandidat fitur Pro.
16. Pantau request/hari, endpoint terpopuler, issue masuk. Rilis patch bulanan.
17. Bila ada peminat API berbayar: cek syarat payment gateway & kewajiban pendaftaran sendiri
    (bukan nasihat hukum).

## 6. Jangka panjang: apa yang benar-benar berguna

### 6.1 Distribusi & star
- Yang bekerja: GIF demo di README, README yang jelas dalam 30 detik pertama, rilis rutin,
  issue `good first issue` yang nyata, jawaban yang membantu di Discussions repo lain.
- Yang tidak bekerja: star2star, spam awesome-list, repo kosong berharap viral.
- Jangan beli star - bisa dianggap abuse dan membahayakan akun.
- 1 rilis kecil per minggu selama 2 bulan pertama lebih berpengaruh daripada 1 rilis besar.

### 6.2 Badge GitHub yang masih relevan (pemilik sudah punya YOLO + Pull Shark)
| Badge | Syarat | Cara halal |
|---|---|---|
| Quickdraw | tutup 1 issue/PR < 5 menit | tutup issue duplikat/spam dengan cepat |
| Pair Extraordinaire | 1 commit `Co-authored-by:` di PR merged | co-author teman di satu PR fitur |
| Galaxy Brain | 2 jawaban accepted di Discussions repo open source | jawab pertanyaan di repo lain |
| Starstruck | repo 16 star | efek samping distribusi |
| Public Sponsor | sponsor 1 orang $1/bln | sponsor kontributor |
| Open Sourcerer | PR merged di beberapa repo orang lain | kontribusi nyata |

### 6.3 Monetisasi bertahap (jangan dibalik urutannya)
1. Gratis: CLI + library (magnet pemakai).
2. API gratis dengan kuota kecil per key (magnet integrasi).
3. Setelah ada yang rutin lewat kuota: paket berbayar (per 100k request / bulanan).
4. Pro: anonymizer, dataset besar, template domain (klinik, e-commerce).
5. Jasa implementasi - margin terbesar di awal, tapi jangan sampai repo terkesan jualan.

Uang di sini datang dari **tim yang butuh API**, bukan dari star. Jangan menambah fitur Pro
sebelum ada bukti orang membutuhkannya.

### 6.4 Kualitas & pemeliharaan
- Generator baru wajib: validator + tes + `--seed` deterministik.
- Ubah aturan di Python → ubah di JS → jalankan tes keduanya (P2.12 membuat ini otomatis).
- Jaga nol dependensi runtime; dependensi dev dibahas di issue dulu.
- Triase issue ±30 menit/minggu; label: `bug`, `enhancement`, `good first issue`, `needs-research`, `wontfix`.
- Jangan merge PR yang mengubah data referensi (provinsi, prefix) tanpa tautan sumber.
- Rilis SemVer: perubahan aturan validasi = minor; perubahan hasil generation = minor/patch.

### 6.5 Keamanan, privasi, legal
- Semua data sintetis. **Jangan pernah** log `value` di `/v1/validate` - itu bisa berisi NIK asli.
- API key lewat `wrangler secret put CUANKIT_KEYS`; rotasi bila bocor; jangan pernah commit.
- README/API docs sudah menyebut: validasi struktural, bukan cek Dukcapil.
- Tambahkan peringatan singkat: jangan dipakai untuk mendaftar layanan nyata / penipuan identitas.
- Lisensi MIT oke untuk kode/library; bila kelak menyertakan dataset, wajib cantumkan lisensi dataset.
- Nama "cuankit" belum dicek trademark-nya.

## 7. Hal yang tidak boleh diklaim
- "Checksum NIK" - tidak ada.
- "Tervalidasi Dukcapil" - hanya struktural.
- "NPWP valid" - belum diimplementasikan.
- "Kode provinsi 93-96 resmi" - belum diverifikasi.
- "API sudah live" - SUDAH live sejak 2026-12-22 (cek `/health`; jangan klaim fitur yang belum ada,
  mis. rate limit/billing memang belum ada).

## 8. Memindahkan proyek ke Hermes / VPS lain

```bash
# di VPS ini
scp /opt/data/projects/cuankit.bundle user@vps-lain:/opt/data/projects/
# di VPS lain
cd /opt/data/projects && git clone cuankit.bundle cuankit && cd cuankit
PYTHONPATH=src python -m unittest discover -s tests && (cd services/worker && node --test test/)
```

Kebutuhan: `git`, `python3` (>= 3.9), `node` (>= 20). Tidak ada dependensi lain.
**Lebih disarankan**: push ke GitHub dulu, lalu VPS lain `git clone` dari GitHub - supaya dua
Hermes tidak punya riwayat berbeda yang nanti bentrok.

Saat serah terima, sampaikan ke Hermes penerima: baca dokumen ini, `README.md`, `docs/ROADMAP.md`,
`docs/GOOD_FIRST_ISSUES.md`, lalu `git log`. Riwayat chat tidak ikut pindah.

## 9. FAQ perintah

```bash
# CLI
PYTHONPATH=src python -m cuankit nik 5 --seed 1
PYTHONPATH=src python -m cuankit nik 2 --province 32 --female --format json
PYTHONPATH=src python -m cuankit phone 3 --format sql --table users --column phone
PYTHONPATH=src python -m cuankit validate nik 3212341708950001     # exit 0 valid, 1 tidak

# GitHub / deploy (butuh login pemilik)
export PATH=/opt/data/bin:$PATH      # gh terinstall di /opt/data/bin/gh
./scripts/publish.sh
cd services/worker && npx wrangler login && npx wrangler deploy && ./scripts/smoke.sh

# bikin ulang artefak transfer
git -C /opt/data/projects/cuankit bundle create /opt/data/projects/cuankit.bundle --all
tar czf /opt/data/projects/cuankit-v0.1.0.tar.gz -C /opt/data/projects cuankit
```
