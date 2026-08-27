"""Cross-check: apakah wallet Grand clan ikut hold token tertentu.

Pakai Birdeye top holders (sudah ada birdeye_token_holders) dan
cocokkan dengan watchlist data/wallet/grand_clan.csv.

Returns jumlah wallet Grand yang hold token + detail. Ini signal
"co-occurrence" (konsep mage) — beberapa smart wallet di token yang
sama sebelum expansion = sinyal kualitas lebih tinggi.
"""
from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from trenches.config import TrenchesConfig
from trenches.data import birdeye_token_holders, DataSourceError, RateLimitError

WATCHLIST = ROOT / "data" / "wallet" / "grand_clan.csv"
TOPHOLDER_LIMIT = 50  # cek top 50 holder


def load_grand_wallets() -> dict[str, str]:
    """Map address -> nama dari watchlist Grand clan."""
    out = {}
    if not WATCHLIST.exists():
        return out
    with open(WATCHLIST, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            addr = (r.get("address") or "").strip()
            if addr:
                out[addr.lower()] = r.get("name") or r.get("handle_fomo") or addr[:8]
    return out


def cross_check_token(cfg: TrenchesConfig, token_address: str,
                      wallets: dict[str, str] | None = None) -> list[dict]:
    """Cek apakah wallet Grand clan ada di top holders token.

    Returns list of {wallet, name, amount_usd}. Kosong = tidak ada match.
    """
    if wallets is None:
        wallets = load_grand_wallets()
    if not wallets:
        return []
    try:
        holders = birdeye_token_holders(cfg, token_address, limit=TOPHOLDER_LIMIT)
    except (DataSourceError, RateLimitError):
        return []
    matches = []
    for h in holders:
        addr = (h.get("address") or "").lower()
        if addr in wallets:
            matches.append({
                "wallet": addr,
                "name": wallets[addr],
                "amount_usd": h.get("amount_usd", 0),
            })
    return matches


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Cross-check token vs Grand clan wallets")
    parser.add_argument("--token", required=True, help="token address (mint)")
    args = parser.parse_args()

    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")

    cfg = TrenchesConfig()
    wallets = load_grand_wallets()
    print(f"Grand clan wallets: {len(wallets)} address")
    time.sleep(1)
    matches = cross_check_token(cfg, args.token, wallets)
    if matches:
        print(f"\n✅ {len(matches)} wallet Grand clan hold token ini:")
        for m in sorted(matches, key=lambda x: -x["amount_usd"]):
            print(f"  {m['name']:<16} ${m['amount_usd']:>12,.0f}")
    else:
        print("\n❌ Tidak ada wallet Grand clan di top holders token ini.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
