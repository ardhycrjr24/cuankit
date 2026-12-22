# Roadmap

## v0.1 - rilis awal (sekarang)
- [x] `nik` generator + validator + parser
- [x] `phone` generator + validator
- [x] `nama` generator
- [x] Output `lines`, `json`, `csv`, `sql`, `--seed`

## v0.2 - data seeding
- [ ] `cuankit seed --sql schema.sql --count 100` → baca nama kolom (`nama`, `nik`, `phone`, `email`)
- [ ] `address`: provinsi → kabupaten/kota → kecamatan → kode pos
- [ ] `--birth-date YYYY-MM-DD` per item, `--birth-year` tidak dipaksa 1 Januari
- [ ] `email` dari nama + domain contoh (`@example.com`)

## v0.3 - entitas lain
- [ ] NPWP 15 digit + format 16 digit (NIK) - butuh riset digit cek, lihat issue #2
- [ ] NIB / KBLI, nomor rekening (struktur), kode pos
- [ ] `anonymize`: ganti data asli di CSV dengan data palsu valid, preserve format

## v0.4 - distribusi
- [ ] Rilis ke PyPI (`pipx install cuankit`)
- [ ] Playground web statis (GitHub Pages, wasm/cli di browser)
- [ ] Action GitHub untuk seed database di CI

## Ide setelahnya
- Hosted API `api.cuankit.dev` (berbayar, core tetap gratis) 
- Template dataset: warung, e-commerce, klinik
