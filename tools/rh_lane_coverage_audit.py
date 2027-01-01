"""K-audit RH lane coverage — liq_mcap_ratio di entry_ctx_json (01/01/2027).

Read-only: agregasi logs/regime_journal.csv (baris SELL), tanpa ubah engine.
Menjawab rekomendasi C Phase 3C (CGPT 01/01): "pastikan semua lane menulis
liq_mcap_ratio di ctx" — apakah masih ada lane yang gagal menulis?

Boundary era (WIB):
  E0 pra-K97   : < 14/10/2026           (kolom entry_ctx_json belum ada)
  E1 K97-K165  : 14/10 -> 10/11/2026    (ctx ada, liq_mcap_ratio belum di snapshot)
  E2 pasca-K165: >= 11/11/2026          (instrumen lengkap — coverage wajib 100%)

Output: bucket per era, per-lane E2, statistik nilai, dump no_ctx E2.
"""
import csv
import json
import collections
import datetime
import os

WIB = datetime.timezone(datetime.timedelta(hours=7))
K97 = int(datetime.datetime(2026, 10, 14, 0, 0, tzinfo=WIB).timestamp())
K165 = int(datetime.datetime(2026, 11, 11, 0, 0, tzinfo=WIB).timestamp())
JOURNAL = os.path.join(os.path.dirname(__file__), "..", "logs", "regime_journal.csv")


def ts_of(row):
    try:
        return int(float(row.get("ts") or 0))
    except (TypeError, ValueError):
        return 0


def wib(ts):
    return datetime.datetime.fromtimestamp(ts, WIB).strftime("%d/%m %H:%M")


def lm_bucket(row):
    raw = (row.get("entry_ctx_json") or "").strip()
    if not raw:
        return "no_ctx", None
    try:
        snap = json.loads(raw)
    except Exception:
        return "ctx_broken", None
    v = snap.get("liq_mcap_ratio")
    if isinstance(v, (int, float)):
        return "lm_known", float(v)
    if isinstance(v, str) and v.strip():
        try:
            return "lm_known", float(v)
        except ValueError:
            return "lm_invalid", None
    return "ctx_no_lm", None


def main():
    rows = []
    with open(JOURNAL, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if "SELL" not in (row.get("event_kind") or "").upper():
                continue
            rows.append(row)

    era_bucket = collections.defaultdict(collections.Counter)
    era_lane = collections.defaultdict(collections.Counter)
    vals, zeros, era2_no_ctx = [], [], []
    for row in rows:
        t = ts_of(row)
        era = "E0_praK97" if t < K97 else ("E1_K97_K165" if t < K165 else "E2_pascaK165")
        lane = (row.get("regime") or "UNKNOWN").strip()
        bname, v = lm_bucket(row)
        era_bucket[era][bname] += 1
        era_lane[(era, lane)][bname] += 1
        if era == "E2_pascaK165":
            if bname == "no_ctx":
                era2_no_ctx.append((wib(t), lane, row.get("symbol"), row.get("exit_reason")))
            if bname == "lm_known":
                if v == 0.0:
                    zeros.append((wib(t), lane, row.get("symbol")))
                else:
                    vals.append(v)

    print(f"Total SELL: {len(rows)}  (K97={K97}, K165={K165})")
    for era in ("E0_praK97", "E1_K97_K165", "E2_pascaK165"):
        print(f"{era}: {dict(era_bucket[era])}")

    print("\nPer-lane E2 (known/no_lm/no_ctx/broken/invalid):")
    for (era, lane), c in sorted(era_lane.items()):
        if era != "E2_pascaK165":
            continue
        print(f"  {lane:24s} {c['lm_known']:4d}/{c['ctx_no_lm']:3d}/{c['no_ctx']:3d}"
              f"/{c['ctx_broken']}/{c['lm_invalid']}")

    print(f"\nE2 no_ctx rows (n={len(era2_no_ctx)}):")
    for x in era2_no_ctx:
        print(f"  {x[0]} {x[1]:12s} {x[2]} {x[3]}")

    print(f"\nlm_known == 0.0 (None->0 pollution): {len(zeros)}")
    for x in zeros[:8]:
        print(f"  {x}")

    if vals:
        vs = sorted(vals)
        n = len(vs)
        q = lambda p: vs[min(n - 1, int(p * n))]
        print(f"\nNilai L/M (n={n}): min={vs[0]:.2f} p25={q(.25):.2f} med={q(.5):.2f} "
              f"p75={q(.75):.2f} max={vs[-1]:.2f}")
        print(f"<5%: {sum(1 for v in vs if v < 5)} | 5-30%: {sum(1 for v in vs if 5 <= v < 30)}"
              f" | >=30%: {sum(1 for v in vs if v >= 30)}")


if __name__ == "__main__":
    main()
