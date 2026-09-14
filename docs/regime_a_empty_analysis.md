# Mengapa Regime A (Early) Belum Tertangkap — Analisis 31/08

## Pertanyaan user
"Kenapa early belum tertangkap hingga saat ini?"

## Temuan (verifikasi data 44 token universe)

### Distribusi regime saat ini
C_POSTPUMP 25 | D_MIGRATED 16 | B_MOMENTUM 3 | **A_EARLY 0**

### Ada 6 token muda (<72 jam) di universe:
| Token | Umur | Mcap | Retrace | Regime final | Alasan bukan A |
|---|---|---|---|---|---|
| 0x0518a3 | 70,5j | $1,69M | -44% | **C_POSTPUMP** | sudah pump+retrace → C menang |
| 0x5173b8 | None | $3,25M | -53% | C_POSTPUMP | pool_created_ts tidak tersedia + retrace -53% → C |
| 0x879218 | 29,4j | $0,68M | -83% | C_POSTPUMP | retrace -83% → C |
| 0xcd5108 | 53,3j | $9,81M | -49% | C_POSTPUMP | mcap $9,8M > $5M + retrace -49% → C |
| 0xd1c2f6 | 61j | $3,49M | -59% | C_POSTPUMP | retrace -59% → C |
| 0xf7579d | 69,3j | $0,09M | -92% | C_POSTPUMP | retrace -92% → C |

## Jawaban berlapis

### 1. Semantik classifier — by design, sesuai PDF
Urutan evaluasi C → B → A. Token muda yang SUDAH pump ≥100% + retrace ≥30%
masuk C_POSTPUMP, bukan A. Regime A hanya untuk token muda yang BELUM pump
(fase discovery murni, PDF bab 3-A: "$3k→$7k→$12k").

Token muda yang sudah pump-retrace = fase C, dan strategi C-MICRO memakai
parameter trenches yang sama persis (pump 100%, retrace 30%, absorb 8 bar,
TP 40/80/150, SL -35%). **Tidak ada strategi yang hilang** — yang berubah
hanya label regime-nya.

### 2. Data
- 0x5173b8 (WIF): pool_created_ts None dari sumber data → tak bisa masuk A
- Universe statis: TrenchesCollectRH paused → token baru hari ini tidak masuk
  universe. Engine butuh discovery sendiri utk menangkap token muda baru.

### 3. Kondisi pasar
Tidak ada token flat-muda di universe saat ini. 6 yang muda semuanya
sudah pump-retrace (fase C).

## Implikasi & opsi
- Peluang trenches-muda TETAP tertangkap via Regime C-MICRO (param identik)
- Kalau ingin Regime A benar-benar aktif: engine perlu discovery token baru
  (trending pools per cycle) — opsi pengembangan berikutnya
- Watchdog data: pool_created_ts None perlu fallback (dexscreener
  pairCreatedAt tersedia)
