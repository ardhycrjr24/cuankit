#!/usr/bin/env bash
# Terbitkan repo ke GitHub dalam sekali jalan (butuh gh CLI yang sudah login).
#   ./scripts/publish.sh              # repo public bernama cuankit
#   VISIBILITY=private ./scripts/publish.sh
#   REPO_NAME=cuankit-api ./scripts/publish.sh
set -euo pipefail

REPO_NAME="${REPO_NAME:-cuankit}"
VISIBILITY="${VISIBILITY:-public}"
DESC="Generator & validator data Indonesia (NIK, nomor HP, nama) — CLI, offline, nol dependensi."
LABEL_GFI="good first issue"

die() { echo "ERROR: $*" >&2; exit 1; }

command -v git >/dev/null || die "git tidak ada"
command -v gh  >/dev/null || die "gh tidak ada. Install: https://cli.github.com (atau 'brew install gh' / 'winget install GitHub.cli')"
gh auth status >/dev/null 2>&1 || die "belum login. Jalankan dulu: gh auth login"

if git remote get-url origin >/dev/null 2>&1; then
  echo ">> remote origin sudah ada: $(git remote get-url origin)"
else
  echo ">> membuat repo $REPO_NAME ($VISIBILITY) dan push..."
  gh repo create "$REPO_NAME" --"$VISIBILITY" --source . --remote origin --push --description "$DESC"
fi
git push -u origin HEAD >/dev/null
echo ">> push selesai: $(gh repo view --json url -q .url)"

echo ">> label + Discussions"
gh label create "$LABEL_GFI" --color 7057ff --description "Cocok untuk kontributor pertama" 2>/dev/null || true
gh label create "needs-research" --color fbca04 --description "Butuh sumber/tautan" 2>/dev/null || true
gh label create "tests" --color 0e8a16 --description "Tes" 2>/dev/null || true
gh label create "enhancement" --color a2eeef --description "Fitur atau perbaikan baru" 2>/dev/null || true
gh label create "refactor" --color c5def5 --description "Rapikan kode tanpa ubah perilaku" 2>/dev/null || true
gh label create "documentation" --color 0075ca --description "Dokumentasi" 2>/dev/null || true
# 'gh repo edit' belum punya flag --enable-discussions di semua versi -> pakai API
gh api -X PATCH "repos/$(gh repo view --json nameWithOwner -q .nameWithOwner)" \
  -F has_discussions=true -F has_issues=true -F has_wiki=false >/dev/null 2>&1 || true

issue() { # issue "<judul>" "<label1,label2>" "<body>"
  local title="$1" labels="$2" body="$3"
  if gh issue list --state all --search "$title" --json title -q '.[].title' 2>/dev/null | grep -Fxq "$title"; then
    echo "   skip (sudah ada): $title"
    return
  fi
  gh issue create --title "$title" --body "$body" --label "$labels" >/dev/null
  echo "   + $title"
}

echo ">> membuat issue good first issue"
issue "Tambah tes untuk nama --format sql" "good first issue,tests" \
"Tulis tes di \`tests/test_cli.py\` untuk \`cuankit nama 2 --format sql\`. Pastikan nama yang mengandung apostrof di-escape benar (tambahkan tes dengan \`'\`)."
issue "Verifikasi kode provinsi pemekaran Papua (93-96)" "good first issue,needs-research" \
"\`PROVINCE_CODES\` di \`src/cuankit/generators.py\` memuat 93 Papua Selatan, 94 Papua Tengah, 95 Papua Pegunungan, 96 Papua Barat Daya. Cocokkan dengan dokumen Kemendagri dan tambahkan tautan sumber di komentar; perbaiki bila keliru."
issue "Riset digit cek NPWP 15 digit" "good first issue,needs-research" \
"Cari algoritma digit ke-9 NPWP dari sumber kredibel. Bila ada, tulis validatornya + tautan sumber. Bila tidak ada spesifikasi resmi, usulkan \`npwp\` hanya validasi struktur dan tulis alasannya di README."
issue "Opsi --birth-date YYYY-MM-DD untuk NIK" "good first issue,enhancement" \
"\`--birth-year\` saat ini selalu memakai 1 Januari. Tambah \`--birth-date\` yang menerima tanggal lengkap, validasi format, tes, dan perbarui README."
issue "Pindahkan prefix HP ke data/prefixes.json" "good first issue,refactor" \
"Pindahkan \`MOBILE_PREFIXES\` ke file JSON yang dibaca saat runtime, tambahkan kolom operator (Telkomsel, Indosat, XL, Smartfren) dengan tautan sumber, dan minimal 3 tes."
issue "Dukung output NDJSON" "good first issue,enhancement" \
"Tambah \`--format ndjson\` (satu objek JSON per baris) di \`formats.py\` plus tes untuk \`nik\` dan \`phone\`."
issue "Dokumentasikan batasan parse() untuk kabupaten/kecamatan" "good first issue,documentation" \
"\`parse()\` mengembalikan \`kabupaten\` dan \`kecamatan\` sebagai 2 digit mentah. Tambahkan nama wilayah (butuh dataset referensi) atau dokumentasikan batasannya di docstring dan README."
issue "Alias --count untuk jumlah data" "good first issue,enhancement" \
"Banyak orang otomatis mengetik \`--count\`. Tambahkan alias di CLI, tes, dan README."

echo
echo "Selesai. Cek: $(gh repo view --json url -q .url)"
echo "Langkah berikutnya: deploy API -> cd services/worker && npx wrangler login && npx wrangler deploy"
