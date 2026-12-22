# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/id/1.1.0/), versi mengikuti [SemVer](https://semver.org/lang/id/).

## [Unreleased]

### Kerapian repo
- `SECURITY.md`, `.editorconfig`, Dependabot (Actions, pip, npm Worker)
- `py.typed` (penanda tipe), metadata `pyproject.toml` lengkap (authors, urls, classifiers)
- Ruff (check + format) dijalankan di CI; 0 peringatan
- README: badge Python versions dan Security Policy, bagian Keamanan & privasi

## [0.1.0] - 2026-12-22

Rilis pertama.

### Ditambahkan
- CLI `cuankit`: `nik`, `phone`, `nama`, `validate nik|phone`, `provinces`
- Generator NIK 16 digit yang patuh struktur (kode provinsi Kemendagri, tanggal lahir +40
  untuk perempuan, nomor urut 4 digit) dengan opsi `--province`, `--female`, `--male`, `--birth-year`
- Validator NIK & nomor HP dengan alasan penolakan, plus `parse(nik)` → provinsi, tanggal lahir, jenis kelamin
- Format output `lines`, `json`, `csv`, `sql` + `--seed` deterministik, `--column`, `--table`
- Library Python `cuankit` (`gen_nik`, `gen_phone`, `gen_nama`, `check_nik`, `check_phone`, `parse`, `generate`)
- API Cloudflare Worker (`services/worker/`): `/v1/nik`, `/v1/phone`, `/v1/nama`, `/v1/validate`, `/provinces`, `/health`,
  CORS, API key opsional (`CUANKIT_KEYS`), count maks 100 (belum di-deploy)
- Tes: 18 tes Python (termasuk paritas Python↔JS) + 12 tes Worker; CI di Python 3.9/3.11/3.13 dan Node 20
- `scripts/publish.sh` (publish + label + issue ke GitHub) dan `services/worker/scripts/smoke.sh`
- `scripts/make_demo_gif.py` untuk membuat `docs/demo.gif` dari output CLI asli
- Dokumen: README, `docs/HANDOFF.md`, `docs/ROADMAP.md`, `docs/GOOD_FIRST_ISSUES.md`, `CONTRIBUTING.md`, Code of Conduct

### Diketahui belum ada
- NPWP (riset digit cek belum selesai), alamat/kode pos, `cuankit seed`, anonymizer
- Rate limit / billing API; rilis PyPI
