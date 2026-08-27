"""Grand Clan Watchlist — anggota clan Grand (FOMO) + address on-chain.

Sumber:
1. FOMO clan page (scraped) — handle + PnL 24h
2. data/wallet/fomo_leaderboard.csv — address on-chain (cross-reference by handle)

Output: data/wallet/grand_clan.csv (watchlist)
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOMO_CSV = ROOT / "data" / "wallet" / "fomo_leaderboard.csv"
OUT = ROOT / "data" / "wallet" / "grand_clan.csv"

# Anggota clan Grand (handle FOMO) — dari halaman clan (24h)
GRAND_MEMBERS = [
    # (display_name, handle_fomo, handle_x, pnl_24h)
    ("Qwerty", "Quanterty", "Quanterty", 387941.72),
    ("Dxrant", "Dxrant", "Dxranteth", 118830.58),
    ("insentos", "insentos", "inse", 82092.00),
    ("Eric", "Eric", "ericceth", 53891.89),
    ("Chun Doo-hwan", "Chun Doo-hwan", "ChunDoohwann", 52597.97),
    ("69", "69", "luver", 36887.97),
    ("444", "444", "fourfourfour", 21800.00),
    ("Ew4rdo", "Ew4rdo", "Ew4rdo", 21000.00),
    ("devv", "devv", "devwyd", 19100.00),
    ("onchain", "onchain", "guard", 4000.00),
    ("Crustball", "Crustball", "crustball", 1800.00),
    ("mostache", "mostache", "mostxche", 1600.00),
    ("Forgivable", "Forgivable", "0xForgivable", 1300.00),
    ("Mike", "Mike", "test", 80.00),
    ("Wutang", "Wutang", "wutangx0", None),
    ("Woz", "Woz", "wozsol", None),
    ("Swarm", "Swarm", "swarmxbt", None),
    ("Grinder", "Grinder", "Grinder", -2200.00),
    ("zzzzzzzzzzz", "zzzzzzzzzzz", "zzzzzzzzz", -6000.00),
    ("Valopa", "Valopa", "buyer", -19000.00),
]


def load_fomo() -> dict:
    """Map handle -> row dari FOMO leaderboard CSV."""
    if not FOMO_CSV.exists():
        return {}
    with open(FOMO_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    by_handle = {}
    for r in rows:
        h = (r.get("userHandle") or "").strip().lower()
        x = (r.get("twitter") or "").split("/")[-1].lower()
        by_handle[h] = r
        by_handle[x] = r
    return by_handle


def main() -> int:
    fomo = load_fomo()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    matched = 0
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["name", "handle_fomo", "handle_x", "address", "pnl_24h",
                    "pnl_all", "trades", "volume", "source"])
        for name, h_fomo, h_x, pnl24 in GRAND_MEMBERS:
            row = fomo.get(h_fomo.lower()) or fomo.get(h_x.lower())
            if row and row.get("address"):
                matched += 1
                w.writerow([name, h_fomo, h_x, row["address"],
                            f"{pnl24:.0f}" if pnl24 is not None else "",
                            row.get("pnl", ""), row.get("numTrades", ""),
                            row.get("totalVolume", ""), "fomo_csv"])
            else:
                w.writerow([name, h_fomo, h_x, "", 
                            f"{pnl24:.0f}" if pnl24 is not None else "",
                            "", "", "", "no_address"])
    print(f"Grand clan: {len(GRAND_MEMBERS)} anggota | {matched} punya address on-chain")
    print(f"Output: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
