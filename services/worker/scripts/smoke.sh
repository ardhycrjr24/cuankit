#!/usr/bin/env bash
# Cek API setelah deploy. Pakai: ./scripts/smoke.sh [base-url]
set -euo pipefail
BASE="${1:-https://cuankit.anakterubuk.web.id}"

echo "== /health"
curl -fsS "$BASE/health" | head -c 300; echo

echo "== /v1/nik?count=3&seed=1"
NIK_JSON=$(curl -fsS "$BASE/v1/nik?count=3&seed=1")
echo "$NIK_JSON" | head -c 300; echo

echo "== determinisme (dua panggilan harus sama)"
A=$(curl -fsS "$BASE/v1/nik?count=3&seed=1")
[ "$A" = "$NIK_JSON" ] && echo "OK: sama" || { echo "GAGAL: berbeda"; exit 1; }

echo "== validasi NIK hasil API lewat /v1/validate"
FIRST=$(printf '%s' "$NIK_JSON" | python3 -c 'import json,sys; print(json.load(sys.stdin)["data"][0])')
curl -fsS "$BASE/v1/validate?kind=nik&value=$FIRST" | python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["valid"], d; print("OK: valid,", d["info"]["provinsi"])'

echo "== /v1/phone?count=2"
curl -fsS "$BASE/v1/phone?count=2&seed=2" | head -c 300; echo

echo "== batas count"
CODE=$(curl -s -o /dev/null -w '%{http_code}' "$BASE/v1/nik?count=101")
[ "$CODE" = "400" ] && echo "OK: 400" || { echo "GAGAL: dapat $CODE"; exit 1; }

echo "== endpoint ngawur harus 404"
CODE=$(curl -s -o /dev/null -w '%{http_code}' "$BASE/tidak-ada")
[ "$CODE" = "404" ] && echo "OK: 404" || { echo "GAGAL: dapat $CODE"; exit 1; }

echo "SEMUA CEK LULUS - $BASE"
