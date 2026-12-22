"""Generator data Indonesia (offline, tanpa dependensi eksternal)."""

from __future__ import annotations

import calendar
import random
from datetime import date

# Kode provinsi (2 digit pertama NIK). Sumber: Kemendagri.
# 93-96 dipakai untuk provinsi pemekaran Papua (2022) - lihat docs/GOOD_FIRST_ISSUES.md #2.
PROVINCE_CODES: dict[int, str] = {
    11: "Aceh",
    12: "Sumatera Utara",
    13: "Sumatera Barat",
    14: "Riau",
    15: "Jambi",
    16: "Sumatera Selatan",
    17: "Bengkulu",
    18: "Lampung",
    19: "Kepulauan Bangka Belitung",
    21: "Kepulauan Riau",
    31: "DKI Jakarta",
    32: "Jawa Barat",
    33: "Jawa Tengah",
    34: "DI Yogyakarta",
    35: "Jawa Timur",
    36: "Banten",
    51: "Bali",
    52: "Nusa Tenggara Barat",
    53: "Nusa Tenggara Timur",
    61: "Kalimantan Barat",
    62: "Kalimantan Tengah",
    63: "Kalimantan Selatan",
    64: "Kalimantan Timur",
    65: "Kalimantan Utara",
    71: "Sulawesi Utara",
    72: "Sulawesi Tengah",
    73: "Sulawesi Selatan",
    74: "Sulawesi Tenggara",
    75: "Gorontalo",
    76: "Sulawesi Barat",
    81: "Maluku",
    82: "Maluku Utara",
    91: "Papua",
    92: "Papua Barat",
    93: "Papua Selatan",
    94: "Papua Tengah",
    95: "Papua Pegunungan",
    96: "Papua Barat Daya",
}

# Prefix 4 digit yang lazim dipakai nomor seluler Indonesia.
# Tanpa klaim operator: pemetaan prefix -> operator sering berubah (mis. merger).
MOBILE_PREFIXES = (
    "0811",
    "0812",
    "0813",
    "0814",
    "0815",
    "0816",
    "0817",
    "0818",
    "0819",
    "0821",
    "0822",
    "0823",
    "0831",
    "0832",
    "0833",
    "0838",
    "0851",
    "0852",
    "0853",
    "0855",
    "0856",
    "0857",
    "0858",
    "0859",
    "0877",
    "0878",
    "0881",
    "0882",
    "0883",
    "0884",
    "0885",
    "0886",
    "0887",
    "0888",
    "0889",
    "0895",
    "0896",
    "0897",
    "0898",
    "0899",
)

_FIRST = [
    "Budi",
    "Siti",
    "Agus",
    "Dewi",
    "Rizky",
    "Putri",
    "Bambang",
    "Sri",
    "Fajar",
    "Intan",
    "Andi",
    "Nur",
    "Dimas",
    "Ayuk",
    "Eko",
    "Wahyu",
    "Tika",
    "Yusuf",
    "Hendra",
    "Lestari",
    "Joko",
    "Ratna",
    "Bayu",
    "Sari",
]
_LAST = [
    "Santoso",
    "Wijaya",
    "Pratama",
    "Nugroho",
    "Hidayat",
    "Kusuma",
    "Saputra",
    "Wulandari",
    "Simatupang",
    "Siregar",
    "Setiawan",
    "Halim",
    "Permana",
    "Maulana",
    "Rahmawati",
    "Gunawan",
    "Susanto",
    "Anggraini",
    "Harahap",
    "Purnama",
]


def _rng(rng: random.Random | None) -> random.Random:
    return rng if rng is not None else random.Random()


def gen_nik(
    rng: random.Random | None = None,
    province: int | None = None,
    birth_date: date | None = None,
    female: bool | None = None,
    serial: int | None = None,
) -> str:
    """Buat NIK 16 digit yang valid secara STRUKTUR (bukan hasil cek Dukcapil).

    Format: PP KK CC DD MM YY SSSS
      PP = kode provinsi, KK = kode kabupaten/kota, CC = kode kecamatan,
      DD = tanggal lahir (+40 bila perempuan), MM = bulan, YY = 2 digit tahun,
      SSSS = nomor urut (>= 1).
    """
    r = _rng(rng)
    if province is None:
        province = r.choice(sorted(PROVINCE_CODES))
    if province not in PROVINCE_CODES:
        raise ValueError(f"kode provinsi tidak dikenal: {province}")

    if birth_date is None:
        year = r.randint(1950, 2008)
        month = r.randint(1, 12)
        day = r.randint(1, calendar.monthrange(year, month)[1])
        birth_date = date(year, month, day)
    if female is None:
        female = r.random() < 0.5
    if serial is None:
        serial = r.randint(1, 9999)
    if not 1 <= serial <= 9999:
        raise ValueError("serial harus 1..9999")

    day = birth_date.day + (40 if female else 0)
    return (
        f"{province:02d}{r.randint(0, 99):02d}{r.randint(0, 99):02d}"
        f"{day:02d}{birth_date.month:02d}{birth_date.year % 100:02d}{serial:04d}"
    )


def gen_phone(rng: random.Random | None = None, length: int | None = None) -> str:
    """Buat nomor HP Indonesian (08xx...), struktur valid. Panjang total 11-13 digit."""
    r = _rng(rng)
    prefix = r.choice(MOBILE_PREFIXES)
    total = length if length is not None else r.choice([11, 12, 13])
    if not 10 <= total <= 13:
        raise ValueError("panjang nomor HP harus 10..13 digit")
    rest = total - len(prefix)
    return prefix + "".join(r.choice("0123456789") for _ in range(rest))


def gen_nama(rng: random.Random | None = None, with_last: bool = True) -> str:
    """Buat nama Indonesia acak."""
    r = _rng(rng)
    if with_last and r.random() < 0.85:
        return f"{r.choice(_FIRST)} {r.choice(_LAST)}"
    return r.choice(_FIRST)


def generate(kind: str, n: int = 1, seed: int | None = None, **kw) -> list[str]:
    """Titik masuk generik: kind in {"nik", "phone", "nama"}."""
    r = random.Random(seed) if seed is not None else random.Random()
    fns = {"nik": gen_nik, "phone": gen_phone, "nama": gen_nama}
    try:
        fn = fns[kind]
    except KeyError:
        raise ValueError(f"jenis data tidak dikenal: {kind}") from None
    out = []
    while len(out) < n:
        v = fn(rng=r, **kw)
        if v not in out:  # hindari duplikat dalam satu batch
            out.append(v)
    return out
