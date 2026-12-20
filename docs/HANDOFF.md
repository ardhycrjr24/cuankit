# HANDOFF — status proyek cuankit

Ditulis supaya Hermes / kontributor lain bisa melanjutkan tanpa membaca riwayat chat.
Terakhir diperbarui: sesi 2026-12 (v0.1.0, 6 commit).

## Apa ini

Tool CLI + library Python untuk membuat & memvalidasi **data uji Indonesia** yang valid
secara struktur (NIK, nomor HP, nama). Open source (MIT). Plus API Cloudflare Worker
(`services/worker/`) untuk rencana layanan berbayar. Monetisasinya belum jalan sama sekali.

## Kondisi sekarang

- Repo ada di `/opt/data/projects/cuankit` (VPS Hermes), branch `main`, **belum ada remote**.
- Tes: `PYTHONPATH=src python -m unittest discover -s tests` → 16 lulus.
  Worker: `cd services/worker && node --test test/` → 12 lulus. Node v26, Python 3.14 (kode
  mendukung >= 3.9). Tidak butuh dependensi runtime.
- Bundle/tarball untuk transfer: `/opt/data/projects/cuankit.bundle`,
  `/opt/data/projects/cuankit-v0.1.0.tar.gz` (dibuat di sesi yang sama; regenerasi setelah commit baru).

## Struktur

```
src/cuankit/generators.py   PROVINCE_CODES, MOBILE_PREFIXES, gen_nik/phone/nama, generate()
src/cuankit/validators.py   check_nik/check_phone/parse (list error; [] = valid)
src/cuankit/formats.py      render() lines/json/csv/sql
src/cuankit/cli.py          argparse: nik, phone, nama, validate, provinces
tests/                      unittest (pytest juga bisa; pyproject atur pythonpath=src)
services/worker/            Cloudflare Worker: src/cuankit.js (port logika), src/index.js, test/, wrangler.toml
scripts/publish.sh          gh repo create + push + label + 8 issue (butuh gh login)
services/worker/scripts/smoke.sh   cek pasca-deploy (diuji lawan Worker lokal, lulus)
docs/GOOD_FIRST_ISSUES.md   8 issue siap buka (sumber yang sama dengan publish.sh)
docs/ROADMAP.md             v0.2 seed/address, v0.3 NPWP/anonymize, v0.4 PyPI/playground
.github/workflows/ci.yml    pytest di Python 3.9/3.11/3.13 + smoke CLI
```

## Keputusan yang sudah diambil (jangan diulang tanpa alasan)

- **NIK tidak punya digit checksum.** Validasi = struktural (kode provinsi Kemendagri, tanggal
  lahir +40 untuk perempuan, serial != 0000). Jangan mengklaim "checksum NIK".
- **NPWP sengaja belum ada.** Sumber komunitas soal digit ke-9 bertentangan (mod-11 vs Luhn
  vs klaim lain). Sudah jadi issue riset.
- **Kode provinsi 93–96** (Papua Selatan/Tengah/Pegunungan/Barat Daya) belum diverifikasi ke
  dokumen Kemendagri → issue.
- **Prefix HP** disimpan sebagai 4 digit (0811…0899) **tanpa** pemetaan operator (sering berubah
  karena merger). Jangan tambah klaim operator tanpa sumber.
- **Domain API: `cuankit.anakterubuk.web.id`** (zone di Cloudflare, NS langston/joselyn). Pemilik
  memilih web.id, bukan .tech. Custom domain butuh zone di akun Cloudflare yang sama dengan Worker.
- **Worker = port JS**, jadi aturan harus sinkron dengan Python. Cek sudah dilakukan: 120 NIK +
  120 HP hasil JS semuanya lolos validator Python.
- README sengaja tidak memuat model bisnis (API berbayar, Pro, sponsor). Jangan tambahkan.

## Belum dikerjakan / terhalang

| Hal | Status |
|---|---|
| Push ke GitHub, buat 8 issue, Discussions | Belum. Butuh login GitHub pemilik (`gh auth login` → `./scripts/publish.sh`). Jangan minta token lewat chat kalau bisa dihindari; utama: pemilik jalankan sendiri. |
| Deploy Worker | Belum. Butuh `npx wrangler login` + `npx wrangler deploy` dari akun pemilik, lalu `./scripts/smoke.sh`. |
| Rilis PyPI | Belum (`python -m build`, upload). |
| GIF demo di README | Belum — prioritas tinggi untuk star. |
| Rate limit / kuota / billing API | Belum ada. Rencana: KV atau Durable Objects + `CUANKIT_KEYS`. |
| v0.2 fitur (`seed`, alamat, NPWP, anonymize) | Belum. Lihat ROADMAP. |

## Cara melanjutkan di VPS lain

```bash
# dari VPS ini atau komputer (bundle ikut di repo? tidak — file terpisah di /opt/data/projects/)
git clone /opt/data/projects/cuankit.bundle cuankit   # atau tar xzf cuankit-v0.1.0.tar.gz
cd cuankit
PYTHONPATH=src python -m unittest discover -s tests    # harus 16 OK
(cd services/worker && node --test test/)              # harus 12 pass
git remote -v                                          # kosong = belum di-push
```

Kalau mau Hermes di VPS lain yang memegang proyek: taruh folder di `/opt/data/projects/cuankit`
(atau di mana pun), pastikan `git`, `python3`, `node` tersedia, lalu ia bisa langsung kerja.
Riwayat chat tidak ikut pindah — dokumen ini + README + ROADMAP adalah konteksnya.
