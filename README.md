<h1 align="center">cuankit</h1>

<p align="center">
  <a href="https://github.com/ardhycrjr24/cuankit/actions/workflows/ci.yml"><img src="https://github.com/ardhycrjr24/cuankit/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
  <a href="#install-development"><img src="https://img.shields.io/badge/python-3.9%20%7C%203.11%20%7C%203.13-blue.svg" alt="Python 3.9 | 3.11 | 3.13"></a>
  <a href="SECURITY.md"><img src="https://img.shields.io/badge/security-policy-green.svg" alt="Security Policy"></a>
  <a href="https://docs.cuankit.anakterubuk.web.id"><img src="https://img.shields.io/badge/docs-docs.cuankit.anakterubuk.web.id-0f766e.svg" alt="Docs"></a>
</p>

<p align="center">
  Generator &amp; validator data Indonesia yang valid secara <strong>struktur</strong>: NIK, nomor HP, nama.<br>
  Jalan offline, nol dependensi, output siap tempel ke JSON / CSV / SQL.
</p>

<p align="center">
  Landing page: <a href="https://docs.cuankit.anakterubuk.web.id"><strong>docs.cuankit.anakterubuk.web.id</strong></a>
</p>

<p align="center">
  <img src="docs/demo.gif" alt="demo cuankit" width="720">
</p>

## Apa ini?

Tool kecil buat bikin **data uji palsu yang formatnya benar**, khusus Indonesia. Satu perintah
langsung keluar data siap pakai, nggak perlu isi manual atau ngasal.

```bash
cuankit nik 3
cuankit nik --count 5
cuankit nik 2 --province 32 --female --format json
cuankit phone 2 --format sql --table users --column phone
cuankit validate nik 1960834902867365
```

Contoh output asli:

```text
$ cuankit nik 3 --seed 1
1960834902867365
7155774404006387
1175130908943749

$ cuankit validate nik 1960834902867365
VALID
  provinsi: Kepulauan Bangka Belitung | lahir: 09-02-86 | P
```

## Masalah yang diselesaikan

Setiap developer yang bikin aplikasi (data pelanggan, kasir, pendaftaran) butuh data uji
untuk testing atau demo. Kalau diisi sendiri, datanya sering ngawur: NIK 16 digit dengan
kode provinsi yang tidak ada, atau tanggal lahir 31 Februari, jadi validasi di kode susah
diuji. Library faker internasional juga ikut format Amerika, nomor teleponnya tidak diawali
`08`.

cuankit menutup celah itu:

- **NIK** patuh aturan asli: 2 digit pertama kode provinsi (32 = Jawa Barat), tanggal lahir
  di tengah (+40 kalau perempuan), 4 digit terakhir nomor urut.
- **Bisa membaca NIK**: `cuankit validate nik <nilai>` mengembalikan VALID/TIDAK VALID
  beserta alasannya, dan `parse()` membongkar provinsi, tanggal lahir, serta jenis kelamin.
- **Nomor HP** memakai prefix seluler yang lazim (0811-0899) dan panjang 10-13 digit.
- **Siap tempel**: output `lines`, `json`, `csv`, atau `sql` (`--seed` untuk hasil yang
  selalu sama).

Bukan pengganti pengecekan Dukcapil: ini validasi **struktur**, bukan status terdaftar.

## Kenapa bukan faker biasa?

- **Aturan lokal yang benar**: kode provinsi Kemendagri, encoding tanggal lahir NIK
  (tanggal + 40 untuk perempuan), prefix operator seluler.
- **Validator + parser**, bukan cuma generator: `validate` / `parse` membongkar NIK
  jadi provinsi, tanggal lahir, jenis kelamin.
- **Format output** langsung dipakai: `lines`, `json`, `csv`, `sql`.
- **Deterministik** dengan `--seed` → cocok untuk snapshot test dan CI.
- **Nol dependensi**: satu file pip install, jalan di Python 3.9+.

## Install (development)

```bash
git clone https://github.com/ardhycrjr24/cuankit
cd cuankit
python -m pip install -e ".[dev]"
pytest -q
```

Atau tanpa install:

```bash
PYTHONPATH=src python -m cuankit nik 5
```

## Perintah

| Perintah | Keterangan |
|---|---|
| `cuankit nik [n]` | NIK 16 digit. Opsi: `--province`, `--female`, `--male`, `--birth-year` |
| `cuankit phone [n]` | Nomor HP `08xx`, 10-13 digit |
| `cuankit nama [n]` | Nama Indonesia acak |
| `cuankit validate nik <val>` | Exit 0 = valid, 1 = tidak valid |
| `cuankit validate phone <val>` | Sama, untuk nomor HP |
| `cuankit provinces` | Daftar kode provinsi |

Opsi umum: `--count N` (alias jumlah `[n]`), `--format lines|json|csv|sql`, `--seed N`, `--column`, `--table`.

## Batasan (jujur)

- Validasi ini **struktural**, bukan pengecekan ke data Dukcapil. NIK asli belum tentu
  lolos dan NIK buatan ini belum tentu terdaftar.
- NIK **tidak punya digit checksum** resmi; jadi tidak ada "checksum NIK".
- NPWP belum diimplementasikan (lihat roadmap) karena spesifikasi digit cek-nya tidak
  dipublikasikan secara resmi dan sumber komunitas saling bertentangan.
- `--birth-year` memakai tanggal 1 Januari; tanggal/bulan tidak bisa dipaksa per komponen dulu.

## Roadmap

- [ ] `cuankit seed --table users --count 100` → SQL/CSV siap pakai dari nama kolom
- [ ] `cuankit address` (provinsi → kota → kecamatan → kode pos)
- [ ] NPWP 15 & 16 digit
- [ ] Anonymizer: samarkan data asli jadi data palsu valid
- [ ] Playground web statis

Lihat `docs/ROADMAP.md` dan `docs/GOOD_FIRST_ISSUES.md`. Rencana jangka panjang & catatan
serah terima: `docs/HANDOFF.md`.

## Keamanan & privasi

- Semua data yang dihasilkan bersifat sintetis; tidak ada telemetri.
- Validasi bersifat struktural, bukan pengecekan ke Dukcapil. Jangan pakai hasilnya untuk
  mendaftar layanan nyata.
- Laporkan celah lewat [SECURITY.md](SECURITY.md); jangan menempel data pribadi asli di issue.

## Kontribusi

Baca `CONTRIBUTING.md`. Issues berlabel `good first issue` selalu tersedia.

## Lisensi

MIT © 2026 Anak Terubuk Dev, kontributor cuankit

Lihat [LICENSE](LICENSE) untuk detail lengkap.
