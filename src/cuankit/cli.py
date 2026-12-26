"""CLI cuankit."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from . import __version__
from .formats import render
from .generators import PROVINCE_CODES, generate
from .validators import check_nik, check_phone, parse

COMMON = dict(
    n=("n", dict(type=int, nargs="?", default=1, help="jumlah data (default 1)")),
    fmt=("--format", dict(choices=["lines", "json", "csv", "sql"], default="lines", help="format output")),
    seed=("--seed", dict(type=int, default=None, help="seed acak agar hasil deterministik")),
    column=("--column", dict(default="value", help="nama kolom untuk json/csv/sql")),
    table=("--table", dict(default="seed", help="nama tabel untuk format sql")),
)


def _add_common(p: argparse.ArgumentParser) -> None:
    for _, (flags, kw) in COMMON.items():
        p.add_argument(flags, **kw)
    p.add_argument("--count", type=int, default=None, help="alias jumlah data, sama seperti [n]")


def _run_gen(args, kind: str) -> int:
    kw = {}
    if kind == "nik":
        if args.province is not None:
            if args.province not in PROVINCE_CODES:
                print(f"error: kode provinsi tidak dikenal: {args.province}", file=sys.stderr)
                return 2
            kw["province"] = args.province
        if args.female:
            kw["female"] = True
        elif args.male:
            kw["female"] = False
        if args.birth_year:
            kw["birth_date"] = date(args.birth_year, 1, 1)
    vals = generate(kind, n=args.count if args.count is not None else args.n, seed=args.seed, **kw)
    print(render(vals, fmt=args.format, column=args.column, table=args.table))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="cuankit",
        description="Generator & validator data Indonesia yang valid secara struktur. Offline, tanpa dependensi.",
    )
    p.add_argument("--version", action="version", version=f"cuankit {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("nik", help="generate NIK (16 digit)")
    _add_common(sp)
    sp.add_argument("--province", type=int, help="kode provinsi, mis. 32 (Jawa Barat)")
    sp.add_argument("--female", action="store_true", help="paksa jenis kelamin perempuan")
    sp.add_argument("--male", action="store_true", help="paksa jenis kelamin laki-laki")
    sp.add_argument("--birth-year", type=int, help="tahun lahir (tanggal/bulan acak)")
    sp.set_defaults(func=lambda a: _run_gen(a, "nik"))

    sp = sub.add_parser("phone", help="generate nomor HP Indonesia")
    _add_common(sp)
    sp.set_defaults(func=lambda a: _run_gen(a, "phone"))

    sp = sub.add_parser("nama", help="generate nama Indonesia")
    _add_common(sp)
    sp.set_defaults(func=lambda a: _run_gen(a, "nama"))

    sp = sub.add_parser("validate", help="validasi NIK atau nomor HP")
    sp.add_argument("kind", choices=["nik", "phone"])
    sp.add_argument("value")
    sp.add_argument("--json", action="store_true", dest="as_json")

    def _validate(a) -> int:
        errs = check_nik(a.value) if a.kind == "nik" else check_phone(a.value)
        info = parse(a.value) if a.kind == "nik" and not errs else None
        if a.as_json:
            print(json.dumps({"valid": not errs, "errors": errs, "info": info}, ensure_ascii=False, indent=2))
        else:
            print("VALID" if not errs else "TIDAK VALID")
            for e in errs:
                print(f"  - {e}")
            if info:
                print(
                    f"  provinsi: {info['provinsi']} | lahir: {info['tanggal_lahir']} | {info['jenis_kelamin']}"
                )
        return 0 if not errs else 1

    sp.set_defaults(func=_validate)

    sp = sub.add_parser("provinces", help="tampilkan daftar kode provinsi")
    sp.set_defaults(func=lambda a: (print("\n".join(f"{k}  {v}" for k, v in PROVINCE_CODES.items())), 0)[1])

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args) or 0


if __name__ == "__main__":
    raise SystemExit(main())
