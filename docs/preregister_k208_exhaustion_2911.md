# PREREG K208 — Seller Exhaustion & Buyer Dominance (shadow, entry-only)

Dibuat: 29/11/2026 · Status: MODUL DIPASANG (log-only, nol gate) · Vonis: ditunda

## Sumber & batasan
- Ide: share ChatGPT user 29/11 ("Seller Exhaustion & Buyer Dominance Detector",
  Solana + Robinhood). **Angka di share (TP +4%/SL -2,5%, 65% WR, threshold
  -40%/1,5/2,0) BUKAN dipakai** — itu default tak teruji & tanpa biaya trading.
  K208 = modul ENTRY saja; exit tetap framework eksisting (K134 NOMFE, K85
  trailing, uji shadow K204). NOL TP/SL baru.
- Data: NOL API baru. Reuse 1 call/cycle `gmgn-cli track smartmoney` (K28) —
  agregat buy/sell USD + maker unik per token per cycle → history antar-cycle
  di `logs/k208_flow_history.json` (TTL 48j). Snapshot kandidat dari state
  (vol_ratio, Δholders, absorb, lower-highs, mcap, liq) — semua sudah dihitung.

## Kontrak jsonl (`logs/regime_seller_exhaustion.jsonl`)
- event `flow`   : per cycle per token di stream K28 — buy_usd, sell_usd,
  bs_ratio, sellers, buyers, delta_sellers vs cycle sebelumnya.
- event `cand`   : per kandidat BUY (SEMUA regime, snapshot SEBELUM gate K84) —
  fitur di atas + skor heuristik `se_score` (0-100, HIPOTESIS, bukan keputusan).
- event `pair`   : pasangan outcome forward — cand yang berumur 20-72j
  dipasangkan dgn harga live saat token discan lagi → fwd_ret_pct (24-72j).
  Ini pengganti "exit" karena modul tidak trading.

## Hipotesis prereg (diuji FORWARD, bukan tuning dulu)
H1: kandidat dgn `bs_ratio ≥ 1.5` DAN `delta_sellers ≤ 0` (penjual menurun)
    punya median fwd_ret 24-72j LEBIH TINGGI daripada kandidat tanpa sinyal.
H2: kandidat B-quality-fail (vol_ratio < 1.0) yang punya sinyal exhaustion
    tidak lebih buruk dari baseline B-lolos → kandidat utk selamatkan dari
    fail-closed data-kosong.
Skor se_score (bobot awal, akan diukur bukan divonis): bs_ratio 40p,
Δsellers 25p, Δholders>0 15p, vol_ratio≥0.8 10p, liq≥$30k 10p.

## Vonis (kriteria terkunci SEBELUM melihat hasil)
- Minimal n=30 pasangan `pair` per kelas (sinyal vs tanpa), window evaluasi
  ≥30 hari, kedua sub-periode konsisten (split 15/15).
- H1 lolos bila: median fwd_ret kelas-sinyal > kelas-tanpa ≥ +3pp DAN WR-nya
  ≥ baseline +5pp. Kalau cuma 1 dari 2 → lanjut observe, tidak jadi gate.
- Uji biaya: semua return dihitung NET cost 0,9% all-in (jebakan K207-link:
  scalping 4% tanpa cost = ilusi).
- Vonis negatif = modul dimatikan (flag False), tidak ada iterasi threshold
  berulang pada data yang sama (anti p-hacking).

## Wiring & rollback
- Flag `seller_exhaustion_enabled` (config, default True tapi LOG-ONLY — tidak
  pernah memblokir/mengubah event apa pun). Rollback: flag False + restart.
- Call-site: 2 (agregat flow setelah K28; snapshot kandidat di blok BUY
  sebelum K84, scope variabel eksplisit — lesson K148/K159c).
- Test: unit test menulis ke PATH sandbox (`*_UNITTEST.jsonl`), BUKAN produksi
  (pitfall K204 29/11).
