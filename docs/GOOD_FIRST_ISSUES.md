# Good first issues (siap dipakai buat buka issue di GitHub)

Buka masing-masing sebagai issue terpisah, lalu beri label `good first issue` (+ `enhancement`
atau `bug`). Klik "New issue → Open a blank issue" kalau template belum muncul.

---

## 1. Tambah tes untuk `nama --format sql`
**Label:** good first issue, tests
Tulis tes di `tests/test_cli.py` untuk `cuankit nama 2 --format sql`. Pastikan nama dengan
karakter apostrof tetap di-escape benar (tambahkan tes karakter `'`).

## 2. Verifikasi kode provinsi pemekaran Papua (93-96)
**Label:** good first issue, docs, needs-research
`PROVINCE_CODES` di `src/cuankit/generators.py` memuat 93 Papua Selatan, 94 Papua Tengah,
95 Papua Pegunungan, 96 Papua Barat Daya. Cek ke dokumen Kemendagri dan tambahkan tautan
sumber di komentar. Perbaiki bila kodenya berbeda.

## 3. Riset digit cek NPWP 15 digit
**Label:** good first issue, needs-research
Cari algoritma digit ke-9 NPWP dari sumber yang kredibel. Bila ketemu, tulis validatornya
beserta tautan sumber; bila tidak ada spesifikasi resmi, usulkan supaya `npwp` hanya
memvalidasi struktur dan tulis alasannya di README.

## 4. `--birth-date YYYY-MM-DD` untuk NIK
**Label:** good first issue, enhancement
`--birth-year` saat ini selalu memakai 1 Januari. Tambah opsi `--birth-date` yang menerima
tanggal lengkap, plus validasi format dan tes. Perbarui README.

## 5. Simpan daftar prefix operator di `data/prefixes.json`
**Label:** good first issue, good second issue, refactor
Pindahkan `MOBILE_PREFIXES` ke file JSON yang dibaca saat runtime, dan tambahkan kolom
operator (Telkomsel, Indosat, XL, Smartfren, Hutchison). Sertakan tautan sumber dan minimal 3 tes.

## 6. Dukung output NDJSON
**Label:** good first issue, enhancement
Tambah `--format ndjson` (satu objek JSON per baris) di `formats.py`, lalu tes untuk
`nik` dan `phone`.

## 7. Lengkapi `parse()` dengan kode kabupaten/kecamatan
**Label:** good first issue, enhancement
`parse()` sudah mengembalikan `kabupaten` dan `kecamatan` sebagai 2 digit mentah. Tambahkan
nama wilayah (butuh dataset referensi) atau setidaknya dokumentasikan batasannya di docstring.

## 8. Tambah `--count` alias untuk `n`
**Label:** good first issue, enhancement
Beberapa orang otomatis mengetik `--count`. Tambahkan alias di CLI, tes, dan README.
