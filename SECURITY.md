# Security Policy

## Versi yang didukung

Hanya branch `main` dan rilis terakhir yang menerima perbaikan keamanan.

## Melaporkan celah

Jangan buka issue publik untuk masalah keamanan.

- Pakai **Security -> Report a vulnerability** di tab Security repo GitHub
  (private vulnerability reporting), atau
- hubungi pengelola di [github.com/ardhycrjr24](https://github.com/ardhycrjr24) lewat pesan privat.

Sertakan versi (`cuankit --version`), OS/Python, perintah yang dijalankan, dan output lengkap.
Jangan menempel data pribadi asli: semua data di proyek ini harus sintetis.

Kami mengonfirmasi laporan dalam 7 hari dan memberi tahu saat perbaikan dirilis.

## Ruang lingkup

Yang dianggap celah keamanan:

- Nilai yang seharusnya valid (NIK/HP hasil generator) tapi ditolak validator sendiri
- Celah di Worker API (`services/worker/`): autentikasi `CUANKIT_KEYS` bisa dilewati, CORS
  membuka hal yang seharusnya tertutup, log berisi data pengguna
- Input yang membuat proses crash tak terkendali (ReDoS, loop tak berujung) pada `validate`

Di luar ruang lingkup:

- NIK hasil generator tidak cocok dengan data Dukcapil (ini alat data uji, bukan verifikasi identitas)
- "Kode provinsi 93-96 belum diverifikasi" (itu catatan data, bukan celah)

## Prinsip

- Semua pemrosesan berjalan lokal; tidak ada telemetri.
- Worker API tidak boleh mencatat nilai `value` dari `/v1/validate` (bisa berisi NIK asli).
- Data yang dihasilkan alat ini sintetis dan tidak boleh dipakai untuk mendaftar layanan nyata.
