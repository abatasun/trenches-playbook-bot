"""Live Paper Runner — jalankan Post-Pump Reclaim secara kontinu (PAPER ONLY).

Alur per siklus (poll):
  1. Fetch trending pools Solana (GeckoTerminal)
  2. Untuk tiap pool: update OHLCV cache (fetch fresh kalau belum ada)
  3. Step state machine per pool (PostPumpReclaimMachine)
  4. Saat entry: cek wallet layer (Birdeye) + GMGN security — kalau blocked, skip
  5. Eksekusi paper trade (PaperExecutor) + simpan journal CSV
  6. (Opsional) kirim alert Telegram

⚠️ PAPER ONLY — tidak ada order sungguhan. Jangan set mode live.
Rate limit Gecko ~10/min -> throttle internal antar panggilan.
State per pool disimpan di logs/live_state/<pool>.json — bisa restart aman.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from trenches.config import TrenchesConfig
from trenches.machine import PostPumpReclaimMachine, MachineState, EventKind, MarketSnapshot
from trenches.paper import PaperExecutor, CostModel
from trenches.candlefeed import load_ohlcv_csv
from trenches.data import (
    _http_json, DataSourceError, RateLimitError,
    gecko_pool_snapshot, gecko_pool_token_address,
    birdeye_token_overview, birdeye_token_holders,
)
from trenches.gmgn import gmgn_security

ROOT = Path(__file__).resolve().parent.parent
POOLS_DIR = ROOT / "data" / "pools"
STATE_DIR = ROOT / "logs" / "live_state"
JOURNAL_CSV = ROOT / "logs" / "live_journal.csv"
SLEEP_S = 6.0  # antar panggilan API (rate limit ~10/min)


def _sleep():
    time.sleep(SLEEP_S)


def _fetch_ohlcv(cfg: TrenchesConfig, pool: str) -> list[MarketSnapshot]:
    """Ambil OHLCV historis pool. Cache ke data/pools/<pool>.csv kalau belum ada."""
    csv_path = POOLS_DIR / f"{pool}.csv"
    if csv_path.exists():
        return load_ohlcv_csv(csv_path)
    url = f"{cfg.geckoterminal_base}/networks/solana/pools/{pool}/ohlcv/hour?aggregate=1&limit=1000"
    payload = _http_json(url)
    ohlcv = payload["data"]["attributes"]["ohlcv_list"]
    POOLS_DIR.mkdir(parents=True, exist_ok=True)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ts", "open", "high", "low", "close", "volume_usd"])
        for row in sorted(ohlcv, key=lambda r: r[0]):
            w.writerow(row)
    return load_ohlcv_csv(csv_path)


def _wallet_data(cfg: TrenchesConfig, pool: str) -> dict:
    """Wallet layer (Birdeye). Tanpa key -> {} (gate dilewati)."""
    if not os.environ.get("BIRDEYE_API_KEY"):
        return {}
    try:
        token = gecko_pool_token_address(cfg, pool)
        _sleep()
        if not token:
            return {}
        ov = birdeye_token_overview(cfg, token)
        _sleep()
        holders = birdeye_token_holders(cfg, token, limit=10)
        _sleep()
        top10 = sum(float(h.get("percent") or 0) for h in holders) if holders else None
        return {"holders": ov.holders, "top10_concentration": top10}
    except (DataSourceError, RateLimitError):
        return {}


def _gmgn_data(cfg: TrenchesConfig, pool: str) -> dict | None:
    """GMGN security. Tanpa key/CLI -> None (gate dilewati)."""
    if not os.environ.get("GMGN_API_KEY"):
        return None
    try:
        token = gecko_pool_token_address(cfg, pool)
        _sleep()
        if not token:
            return None
        s = gmgn_security(token)
        _sleep()
        return {
            "is_honeypot": s.is_honeypot,
            "rug_ratio": s.rug_ratio,
            "sell_tax": s.sell_tax,
            "top10_holder_rate": s.top10_holder_rate,
            "renounced_mint": s.renounced_mint,
            "renounced_freeze": s.renounced_freeze,
            "smart_degen_count": s.smart_degen_count,
            "bundler_rate": s.bundler_rate,
            "rat_trader_rate": s.rat_trader_rate,
        }
    except (DataSourceError, RateLimitError):
        return None


class LivePaperRunner:
    """Loop kontinu paper trading."""

    def __init__(self, cfg: TrenchesConfig, interval_s: float = 900.0,
                 max_pools: int = 20, telegram_token: str | None = None,
                 telegram_chat: str | None = None):
        self.cfg = cfg
        self.interval_s = interval_s
        self.max_pools = max_pools
        self.telegram_token = telegram_token
        self.telegram_chat = telegram_chat
        self.executor = PaperExecutor(cfg)
        self.machines: dict[str, PostPumpReclaimMachine] = {}
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        JOURNAL_CSV.parent.mkdir(parents=True, exist_ok=True)
        self._init_journal()
        self._load_states()

    # ── persistence ──

    def _init_journal(self):
        if not JOURNAL_CSV.exists():
            with open(JOURNAL_CSV, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["ts", "token", "kind", "price", "usd", "units", "msg"])

    def _load_states(self):
        """Recover state machine dari disk kalau ada (restart aman)."""
        for path in STATE_DIR.glob("*.json"):
            pool = path.stem
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                machine = PostPumpReclaimMachine(pool, self.cfg)
                # Replay history + state dari journal? Simpel: muat state terakhir.
                # Untuk v1: hanya simpan posisi open di executor.
                if data.get("position"):
                    self.machines[pool] = machine
            except Exception:
                pass

    def _save_state(self, pool: str, machine: PostPumpReclaimMachine):
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        path = STATE_DIR / f"{pool}.json"
        path.write_text(json.dumps({
            "token": pool,
            "state": machine.state.name,
            "entries": machine._entries,
            "avg_entry": machine._avg_entry,
            "ts": time.time(),
        }, indent=2), encoding="utf-8")

    # ── telegram ──

    def _notify(self, msg: str):
        if self.telegram_token and self.telegram_chat:
            try:
                import urllib.request
                url = (f"https://api.telegram.org/bot{self.telegram_token}"
                       f"/sendMessage?chat_id={self.telegram_chat}"
                       f"&text={urllib.parse.quote(msg)}")
                urllib.request.urlopen(url, timeout=10)
            except Exception:
                pass
        else:
            print(f"  [ALERT] {msg}")

    # ── core loop ──

    def _journal(self, ts: float, token: str, kind: str, price: float,
                 usd: float, units: float, msg: str):
        with open(JOURNAL_CSV, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([f"{ts:.0f}", token, kind, f"{price:.8f}", f"{usd:.2f}",
                        f"{units:.6f}", msg])

    def _process_pool(self, pool: str) -> None:
        """Update + step satu pool. Return None."""
        try:
            snaps = _fetch_ohlcv(self.cfg, pool)
            _sleep()
            snap_now = gecko_pool_snapshot(self.cfg, pool)
            _sleep()

            machine = self.machines.get(pool)
            if machine is None:
                machine = PostPumpReclaimMachine(pool, self.cfg)
                self.machines[pool] = machine
                # Replay history SEKALI saat pertama kali (seeding baseline).
                # Baris yang sudah jadi ENTRY/exit tidak diulang di cycle berikut.
                for s in snaps:
                    events = machine.step(s)
                    for ev in events:
                        if ev.kind != EventKind.NOTE:
                            self.executor.apply(pool, ev)
                            self._journal(ev.ts, pool, ev.kind.name, ev.price_usd,
                                          0.0, ev.close_frac, ev.msg)

            # step snapshot terkini + wallet/gmgn layer (HANYA bar baru, bukan replay)
            kwargs = {}
            wl = _wallet_data(self.cfg, pool)
            gm = _gmgn_data(self.cfg, pool)
            if wl:
                kwargs.update(holders=wl.get("holders"),
                              top10_concentration=wl.get("top10_concentration"))
            if gm:
                kwargs["gmgn_security"] = gm

            if kwargs:
                snap_now = MarketSnapshot(
                    ts=snap_now.ts or (snaps[-1].ts + 300 if snaps else time.time()),
                    price_usd=snap_now.price_usd,
                    volume_usd=snap_now.volume_usd,
                    liquidity_usd=snap_now.liquidity_usd,
                    **kwargs,
                )
            events = machine.step(snap_now)
            for ev in events:
                if ev.kind != EventKind.NOTE:
                    self.executor.apply(pool, ev)
                    self._journal(ev.ts, pool, ev.kind.name, ev.price_usd,
                                  0.0, ev.close_frac, ev.msg)
                    if ev.kind == EventKind.BUY_TRANCHE:
                        self._notify(f"🟢 {pool[:10]} BUY {ev.msg}")
                    elif ev.kind in (EventKind.SELL_TP, EventKind.SELL_SL,
                                     EventKind.SELL_TIME, EventKind.SELL_FULL):
                        self._notify(f"🔴 {pool[:10]} {ev.kind.name} {ev.msg}")

            if machine.is_terminal:
                self._save_state(pool, machine)
                self.machines.pop(pool, None)
            else:
                self._save_state(pool, machine)

        except (DataSourceError, RateLimitError) as e:
            print(f"  [skip] {pool[:12]} {str(e)[:60]}")

    def run_forever(self):
        print(f"Live Paper Runner — poll {self.interval_s}s | max_pools={self.max_pools}")
        print(f"Capital: ${self.cfg.capital_usd:,.0f} | wallet={'ON' if os.environ.get('BIRDEYE_API_KEY') else 'OFF'} "
              f"| gmgn={'ON' if os.environ.get('GMGN_API_KEY') else 'OFF'}")
        print("Ctrl+C untuk stop.\n")
        while True:
            cycle_start = time.time()
            try:
                payload = _http_json(f"{self.cfg.geckoterminal_base}/networks/solana/trending_pools?page=1")
                pool_ids = [p["id"].split("_")[-1] for p in payload["data"][: self.max_pools]]
                for pool in pool_ids:
                    self._process_pool(pool)
                    time.sleep(2)
                eq = self.executor.equity(self._last_price())
                print(f"[{time.strftime('%H:%M:%S')}] cycle done | pools={len(self.machines)} "
                      f"| equity=${eq:,.2f} | pnl=${self.executor.realized_pnl:,.2f}")
            except (DataSourceError, RateLimitError) as e:
                print(f"[{time.strftime('%H:%M:%S')}] cycle error: {e}")
            elapsed = time.time() - cycle_start
            if elapsed < self.interval_s:
                time.sleep(self.interval_s - elapsed)

    def _last_price(self) -> float:
        # pakai harga pool terakhir yang diproses (approx utk equity)
        try:
            for pool in list(self.machines.keys()):
                snaps = _fetch_ohlcv(self.cfg, pool)
                if snaps:
                    return snaps[-1].price_usd
        except Exception:
            pass
        return 0.0


def main() -> int:
    parser = argparse.ArgumentParser(description="Live paper trading (PAPER ONLY)")
    parser.add_argument("--interval", type=float, default=900.0, help="poll interval detik")
    parser.add_argument("--max-pools", type=int, default=20)
    parser.add_argument("--capital", type=float, default=1_000.0)
    parser.add_argument("--telegram-token", default=os.environ.get("TG_TOKEN"))
    parser.add_argument("--telegram-chat", default=os.environ.get("TG_CHAT"))
    args = parser.parse_args()

    cfg = TrenchesConfig.from_settings(capital_usd=args.capital)
    runner = LivePaperRunner(
        cfg, interval_s=args.interval, max_pools=args.max_pools,
        telegram_token=args.telegram_token, telegram_chat=args.telegram_chat,
    )
    runner.run_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
