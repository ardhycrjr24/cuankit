"""Validator struktur untuk data Indonesia. Mengembalikan daftar masalah (kosong = valid)."""
from __future__ import annotations

import calendar
from typing import Optional

from .generators import MOBILE_PREFIXES, PROVINCE_CODES


def check_nik(nik: str) -> list[str]:
    """Validasi NIK secara struktur. Kembalikan list alasan; [] berarti lolos.

    Catatan: NIK tidak punya digit checksum resmi. Validasi ini memeriksa
    panjang, kode provinsi, encoding tanggal lahir, dan nomor urut.
    """
    s = (nik or "").strip().replace("-", "").replace(" ", "")
    errs: list[str] = []
    if not s.isdigit():
        return ["NIK harus berupa 16 digit angka"]
    if len(s) != 16:
        errs.append(f"panjang NIK harus 16 digit, dapat {len(s)}")
        return errs

    prov = int(s[0:2])
    if prov not in PROVINCE_CODES:
        errs.append(f"kode provinsi tidak dikenal: {s[0:2]}")

    day_raw, month, yy = int(s[6:8]), int(s[8:10]), int(s[10:12])
    female = day_raw > 40
    day = day_raw - 40 if female else day_raw
    if not 1 <= month <= 12:
        errs.append(f"bulan tidak valid: {month:02d}")
    else:
        year = 2000 + yy if yy <= 25 else 1900 + yy
        max_day = calendar.monthrange(year, month)[1]
        if not 1 <= day <= max_day:
            errs.append(f"tanggal tidak valid: {day:02d}/{month:02d} (maks {max_day})")
    if int(s[12:16]) == 0:
        errs.append("nomor urut SSSS tidak boleh 0000")
    return errs


def check_phone(phone: str) -> list[str]:
    """Validasi nomor HP Indonesia: 08 + prefix operator dikenal, 10-13 digit."""
    s = (phone or "").strip().replace("-", "").replace(" ", "").replace("+62", "0")
    if not s.isdigit():
        return ["nomor HP harus angka"]
    if not s.startswith("08"):
        return ["nomor HP harus diawali 08"]
    if not 10 <= len(s) <= 13:
        return [f"panjang nomor HP harus 10-13 digit, dapat {len(s)}"]
    prefix = s[:4]  # 4 digit pertama, mis. 0812
    if prefix not in MOBILE_PREFIXES:
        return [f"prefix tidak dikenal: {prefix}"]
    return []


def is_valid_nik(nik: str) -> bool:
    return not check_nik(nik)


def is_valid_phone(phone: str) -> bool:
    return not check_phone(phone)


def parse(nik: str) -> Optional[dict]:
    """Bongkar NIK jadi komponennya. None bila struktur tidak valid."""
    if check_nik(nik):
        return None
    s = nik.strip()
    day_raw = int(s[6:8])
    female = day_raw > 40
    yy = int(s[10:12])
    return {
        "provinsi": PROVINCE_CODES[int(s[0:2])],
        "kode_provinsi": s[0:2],
        "kabupaten": s[2:4],
        "kecamatan": s[4:6],
        "tanggal_lahir": f"{day_raw - 40 if female else day_raw:02d}-{s[8:10]}-{yy:02d}",
        "jenis_kelamin": "P" if female else "L",
        "nomor_urut": s[12:16],
    }
