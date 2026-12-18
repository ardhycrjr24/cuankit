# cuankit

Generator & validator data Indonesia yang valid secara **struktur** — NIK, nomor HP, nama.
Jalan offline, nol dependensi, output siap tempel ke JSON / CSV / SQL.

```bash
cuankit nik 3
cuankit nik 3 --province 32 --female --format json
cuankit phone 2 --format sql --table users --column phone
cuankit validate nik 3212341708950001
```

Contoh output:

```text
$ cuankit nik 3
3212341708950001
3378015603920004
5102992811770002
```

## Kenapa bukan faker biasa?

- **Aturan lokal yang benar**: kode provinsi Kemendagri, encoding tanggal lahir NIK
  (tanggal + 40 untuk perempuan), prefix operator seluler.
- **Validator + parser**, bukan cuma generator: `validate` / `parse` membongkar NIK
  jadi provinsi, tanggal lahir, jenis kelamin.
- **Format output** langsung dipakai: `lines`, `json`, `csv`, `sql`.
- **Deterministik** dengan `--seed` → cocok untuk snapshot test dan CI.
- **Nol dependensi** — satu file pip install, jalan di Python 3.9+.

## Install (development)

```bash
git clone https://github.com/<username>/cuankit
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
| `cuankit phone [n]` | Nomor HP `08xx`, 10–13 digit |
| `cuankit nama [n]` | Nama Indonesia acak |
| `cuankit validate nik <val>` | Exit 0 = valid, 1 = tidak valid |
| `cuankit validate phone <val>` | Sama, untuk nomor HP |
| `cuankit provinces` | Daftar kode provinsi |

Opsi umum: `--format lines|json|csv|sql`, `--seed N`, `--column`, `--table`.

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

Lihat `docs/ROADMAP.md` dan `docs/GOOD_FIRST_ISSUES.md`.

## Kontribusi

Baca `CONTRIBUTING.md`. Issues berlabel `good first issue` selalu tersedia.

## Lisensi

MIT © kontributor cuankit
