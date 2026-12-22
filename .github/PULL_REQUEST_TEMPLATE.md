## Ringkasan

<!-- Apa yang berubah dan kenapa. Tautkan issue: "Fixes #12" -->

## Jenis perubahan

- [ ] Fitur baru
- [ ] Perbaikan bug
- [ ] Dokumentasi
- [ ] Tes
- [ ] Aturan data referensi (provinsi/prefix HP) — **wajib sertakan tautan sumber**

## Cara saya cek

<!-- Perintah yang dijalankan, mis. pytest -q, node --test test/, cuankit nik 3 -->

```text

```

## Daftar periksa

- [ ] `pytest -q` lulus (Python) dan `cd services/worker && node --test test/` lulus bila menyentuh Worker
- [ ] Generator baru punya validator + tes + `--seed`
- [ ] Aturan yang sama sudah diubah di Python **dan** JS (kalau menyentuh validasi/generasi)
- [ ] Tidak ada data pribadi asli (semua sintetis)
- [ ] Versi di `pyproject.toml` naik bila perlu (lihat CONTRIBUTING.md)
