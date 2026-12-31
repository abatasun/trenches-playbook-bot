# PREREG K264 — Checklist Komposit Pra-Entry (adopsi pilar playbook → regime RH)

Dibuat: 31/12/2026 · Status: PREREG (kriteria terkunci SEBELUM evaluasi)
Asal ide: lane Playbook SOL (live_paper) — _risk_checklist 3/4 + tranche + time-stop.
Ruang keputusan: skill `regime-engine-ops` (kanon log-only → OOS split-waktu → promosi).

## 1. Pertanyaan

Apakah skor checklist komposit pra-entry (bukan gate momentum tunggal) membedakan
outcome winner vs loser di regime RH dengan lebih baik dari fitur tunggal eksisting?

Latar: OOS-1 (31/12) membuktikan SEMUA fitur tunggal eksisting (vol_ratio, holders,
mcap24h, biaya, liq/mcap) gugur di tahap desain — "fitur entry eksisting tidak
membedakan winner/loser". Checklist komposit adalah hipotesis kelas baru: kombinasi
multi-sinyal ≥ ambang (pola playbook bab 15 yang terbukti menjaga Playbook SOL
WR 67% / PF ex-top3 1,45 dengan selektivitas 200×).

## 2. Komponen checklist (dari fitur yang SUDAH ada di jurnal RH, coverage ≥40%)

| # | Komponen | Lolos jika | Dasar |
|---|---|---|---|
| C1 | Umur pasar | mcap_usd ≥ $10jt | di bawah itu mikro, K226 floor 100k — (diuji terpisah, bukan bagian gate ini) |
| C2 | Vol confirm | vol_ratio ∈ [1,0; 2,5] | OOS-1: <1,0 gugur blok; >2,5 = euphoria telat (uji empiris di desain) |
| C3 | Holders sehat | holders_delta ≥ -5% | penumpukan pecahan kecil naik/mati = distribusi dini |
| C4 | Biaya wajar | entry_cost_pct ≤ 1,2% | OOS-2: >1,2% Σ korban dominan loss (biaya ekstrem = sinyal basi) |
| C5 | Momentum intak | mcap_24h_pct > -8% | dump-gate K202 OFF; bukan gate, tapi komponen skor (diuji di desain) |

Skor = jumlah komponen lolos (0–5). Checklist BLOK jika skor ≤ 2 (pola playbook:
"2-3 lolos, jangan paksa"; threshold persis dipilih DI FASE DESAIN, bukan di OOS).

## 3. Kriteria lolos (terkunci, pola K208 2-dari-3 + korban)

- n ≥ 100 SELL terpasang dengan ctx lengkap ≥4/5 komponen
- Blok kelas ≤2: median fwd ≥ kelas-lolos +3pp DAN ΣUSD blok < 0 (memblok loss riil)
- WR blok ≤ WR lolos −10pp
- **Korban (must-have, pelajaran K260)**: maksimal 1 winner ≥ +5% terblok; kalau ≥2 → GUGUR
- Konsisten dua sub-periode (desain <01/12, blind ≥01/12)

## 4. Anti-jebakan (mewajibkan, dari sejarah kita)

1. **Anti-fixture-leak**: baris test/placeholder dibuang sebelum agregasi, jumlah dilaporkan
2. **Ctx hanya di baris SELL** — sumber ctx = baris SELL (pitfall K261)
3. Pairing FIFO 1 BUY = 1 SELL, mcap filter pakai mcap ENTRY
4. Net-cost 0,9% all-in
5. Coverage ctx 44% → sampel efektif ~390; kalau n-efektif < 100 → GUGUR di desain, bukan OOS
6. Angka desain HANYA untuk memilih threshold komponen (C2 dst) — keputusan lolos/gugur
   tetap dari kriteria §3 pada window blind

## 5. Eksekusi

1. Script `oos_k264_checklist_rh.py` (pola oos_cooldown_tail_rh.py, audit JSON ke oos_results/)
2. Fase desain: threshold C1–C5 dikunci → hitung skor per trade
3. Fase blind: kriteria §3 tanpa menyentuh data blind
4. Lolos → implementasi flag `entry_checklist_gate` (shadow dulu 2 minggu, pola K262) →
   baru gate live. Gugur → catat vonis, tidak di-re-tune
