// Port logika cuankit (Python) ke JavaScript untuk Cloudflare Workers.
// Aturan sama dengan src/cuankit/generators.py & validators.py di repo utama.

export const PROVINCE_CODES = {
  11: "Aceh", 12: "Sumatera Utara", 13: "Sumatera Barat", 14: "Riau",
  15: "Jambi", 16: "Sumatera Selatan", 17: "Bengkulu", 18: "Lampung",
  19: "Kepulauan Bangka Belitung", 21: "Kepulauan Riau",
  31: "DKI Jakarta", 32: "Jawa Barat", 33: "Jawa Tengah", 34: "DI Yogyakarta",
  35: "Jawa Timur", 36: "Banten",
  51: "Bali", 52: "Nusa Tenggara Barat", 53: "Nusa Tenggara Timur",
  61: "Kalimantan Barat", 62: "Kalimantan Tengah", 63: "Kalimantan Selatan",
  64: "Kalimantan Timur", 65: "Kalimantan Utara",
  71: "Sulawesi Utara", 72: "Sulawesi Tengah", 73: "Sulawesi Selatan",
  74: "Sulawesi Tenggara", 75: "Gorontalo", 76: "Sulawesi Barat",
  81: "Maluku", 82: "Maluku Utara",
  91: "Papua", 92: "Papua Barat", 93: "Papua Selatan",
  94: "Papua Tengah", 95: "Papua Pegunungan", 96: "Papua Barat Daya",
};

export const MOBILE_PREFIXES = [
  "0811", "0812", "0813", "0814", "0815", "0816", "0817", "0818", "0819",
  "0821", "0822", "0823", "0831", "0832", "0833", "0838",
  "0851", "0852", "0853", "0855", "0856", "0857", "0858", "0859",
  "0877", "0878",
  "0881", "0882", "0883", "0884", "0885", "0886", "0887", "0888", "0889",
  "0895", "0896", "0897", "0898", "0899",
];

const FIRST = [
  "Budi", "Siti", "Agus", "Dewi", "Rizky", "Putri", "Bambang", "Sri",
  "Fajar", "Intan", "Andi", "Nur", "Dimas", "Ayuk", "Eko", "Wahyu",
  "Tika", "Yusuf", "Hendra", "Lestari", "Joko", "Ratna", "Bayu", "Sari",
];
const LAST = [
  "Santoso", "Wijaya", "Pratama", "Nugroho", "Hidayat", "Kusuma", "Saputra",
  "Wulandari", "Simatupang", "Siregar", "Setiawan", "Halim", "Permana",
  "Maulana", "Rahmawati", "Gunawan", "Susanto", "Anggraini", "Harahap", "Purnama",
];

// ---- RNG deterministik (mulberry32) ----
export function hashSeed(str) {
  let h = 1779033703 ^ str.length;
  for (let i = 0; i < str.length; i++) {
    h = Math.imul(h ^ str.charCodeAt(i), 3432918353);
    h = (h << 13) | (h >>> 19);
  }
  h = Math.imul(h ^ (h >>> 16), 2246822507);
  h = Math.imul(h ^ (h >>> 13), 3266489909);
  return (h ^ (h >>> 16)) >>> 0;
}

export function mulberry32(a) {
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function makeRng(seed) {
  if (seed === undefined || seed === null || seed === "") return Math.random;
  return mulberry32(hashSeed(String(seed)));
}

export function randInt(rng, lo, hi) {
  return Math.floor(rng() * (hi - lo + 1)) + lo;
}
export function pick(rng, arr) {
  return arr[Math.floor(rng() * arr.length)];
}
function pad(n, w) {
  return String(n).padStart(w, "0");
}
function daysInMonth(year, month) {
  return new Date(Date.UTC(year, month, 0)).getUTCDate();
}

// ---- NIK ----
export function genNik(rng, opts = {}) {
  const province = opts.province ?? pick(rng, Object.keys(PROVINCE_CODES).map(Number));
  if (!PROVINCE_CODES[province]) throw new Error(`kode provinsi tidak dikenal: ${province}`);

  let { year, month, day } = opts.birthDate ?? {};
  if (!year) {
    year = randInt(rng, 1950, 2008);
    month = randInt(rng, 1, 12);
    day = randInt(rng, 1, daysInMonth(year, month));
  }
  const female = opts.female ?? rng() < 0.5;
  const serial = opts.serial ?? randInt(rng, 1, 9999);
  if (!(serial >= 1 && serial <= 9999)) throw new Error("serial harus 1..9999");

  const dd = day + (female ? 40 : 0);
  return (
    pad(province, 2) + pad(randInt(rng, 0, 99), 2) + pad(randInt(rng, 0, 99), 2) +
    pad(dd, 2) + pad(month, 2) + pad(year % 100, 2) + pad(serial, 4)
  );
}

export function checkNik(nik) {
  const s = String(nik ?? "").trim().replace(/[-\s]/g, "");
  if (!/^\d+$/.test(s)) return ["NIK harus berupa 16 digit angka"];
  if (s.length !== 16) return [`panjang NIK harus 16 digit, dapat ${s.length}`];
  const errs = [];
  const prov = Number(s.slice(0, 2));
  if (!PROVINCE_CODES[prov]) errs.push(`kode provinsi tidak dikenal: ${s.slice(0, 2)}`);
  const dayRaw = Number(s.slice(6, 8));
  const month = Number(s.slice(8, 10));
  const yy = Number(s.slice(10, 12));
  const female = dayRaw > 40;
  const day = female ? dayRaw - 40 : dayRaw;
  if (month < 1 || month > 12) {
    errs.push(`bulan tidak valid: ${pad(month, 2)}`);
  } else {
    const year = yy <= 25 ? 2000 + yy : 1900 + yy;
    const max = daysInMonth(year, month);
    if (day < 1 || day > max) errs.push(`tanggal tidak valid: ${pad(day, 2)}/${pad(month, 2)} (maks ${max})`);
  }
  if (Number(s.slice(12, 16)) === 0) errs.push("nomor urut SSSS tidak boleh 0000");
  return errs;
}

export function parseNik(nik) {
  if (checkNik(nik).length) return null;
  const s = String(nik).trim();
  const dayRaw = Number(s.slice(6, 8));
  const female = dayRaw > 40;
  const day = female ? dayRaw - 40 : dayRaw;
  return {
    provinsi: PROVINCE_CODES[Number(s.slice(0, 2))],
    kode_provinsi: s.slice(0, 2),
    kabupaten: s.slice(2, 4),
    kecamatan: s.slice(4, 6),
    tanggal_lahir: `${pad(day, 2)}-${s.slice(8, 10)}-${s.slice(10, 12)}`,
    jenis_kelamin: female ? "P" : "L",
    nomor_urut: s.slice(12, 16),
  };
}

// ---- Nomor HP ----
export function genPhone(rng, opts = {}) {
  const prefix = pick(rng, MOBILE_PREFIXES);
  const total = opts.length ?? pick(rng, [11, 12, 13]);
  if (total < 10 || total > 13) throw new Error("panjang nomor HP harus 10..13 digit");
  let out = prefix;
  for (let i = out.length; i < total; i++) out += randInt(rng, 0, 9);
  return out;
}

export function checkPhone(phone) {
  const s = String(phone ?? "").trim().replace(/[-\s]/g, "").replace(/^\+62/, "0");
  if (!/^\d+$/.test(s)) return ["nomor HP harus angka"];
  if (!s.startsWith("08")) return ["nomor HP harus diawali 08"];
  if (s.length < 10 || s.length > 13) return [`panjang nomor HP harus 10-13 digit, dapat ${s.length}`];
  if (!MOBILE_PREFIXES.includes(s.slice(0, 4))) return [`prefix tidak dikenal: ${s.slice(0, 4)}`];
  return [];
}

// ---- Nama ----
export function genNama(rng, opts = {}) {
  const withLast = opts.withLast ?? true;
  if (withLast && rng() < 0.85) return `${pick(rng, FIRST)} ${pick(rng, LAST)}`;
  return pick(rng, FIRST);
}

// ---- generic ----
export function generate(kind, n, seed, opts = {}) {
  const rng = makeRng(seed);
  const fns = {
    nik: (r, o) => genNik(r, o),
    phone: (r, o) => genPhone(r, o),
    nama: (r, o) => genNama(r, o),
  };
  const fn = fns[kind];
  if (!fn) throw new Error(`jenis data tidak dikenal: ${kind}`);
  const out = [];
  const seen = new Set();
  let guard = 0;
  while (out.length < n && guard < n * 50) {
    const v = fn(rng, opts);
    guard++;
    if (!seen.has(v)) { seen.add(v); out.push(v); }
  }
  return out;
}
