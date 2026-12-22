# Contributing

Terima kasih sudah mampir! Repo ini sengaja dibuat kecil supaya kontribusi pertama
bisa selesai dalam sekali duduk.

## Alur kerja

1. Cari issue berlabel `good first issue` (lihat `docs/GOOD_FIRST_ISSUES.md`).
2. Komentari issue-nya bilang kamu ambil ("saya ambil ya"), biar tidak dobel.
3. Buat branch: `git checkout -b feat/nama-fitur`.
4. Tulis kode + tes, lalu jalankan `pytest -q` dan `ruff check src tests scripts` (plus `ruff format --check`).
5. Buka Pull Request dan tautkan issue-nya (`Fixes #12`).
6. Bila belum punya akses merge, minta review di issue.

## Aturan kode

- Python 3.9+, **tanpa dependensi runtime**. Tambahan dependensi harus dibahas di issue dulu.
- Semua generator baru wajib punya validator di `validators.py` dan tes di `tests/`.
- Nilai acak harus menerima `rng=` dan CLI wajib mendukung `--seed`.
- Jangan sertakan data pribadi asli siapa pun. Semua data harus sintetis.
- Format: baris <= 110 karakter; jalankan `ruff format src tests scripts` sebelum commit.
- Worker JS (`services/worker/`) memakai 2 spasi; tes dengan `node --test test/`.

## Melaporkan bug

Gunakan template issue yang tersedia. Sertakan perintah yang dijalankan dan output
lengkapnya; kalau tentang NIK/HP, sensor 4 digit terakhir.

## Keamanan & privasi

Tool ini untuk data uji. Jangan pernah memakai hasilnya untuk pendaftaran layanan nyata
atau mengaku sebagai orang lain.
