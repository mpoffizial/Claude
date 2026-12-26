"""
SQLite storage: coins, price paths, snapshots for learning, alerts, wallets.
"""

import json
import sqlite3
from pathlib import Path
from typing import Any, Optional

from memecoin_scout.models import Coin
from memecoin_scout.strategy.outcomes import Outcome

DAY = 86400

SCHEMA = """
CREATE TABLE IF NOT EXISTS coins (
    mint TEXT PRIMARY KEY, name TEXT, symbol TEXT, source TEXT, creator TEXT,
    created_at REAL, first_seen REAL, migrated_at REAL, dev_pct REAL,
    twitter TEXT, telegram TEXT, website TEXT, pair TEXT, peak_mcap REAL
);
CREATE INDEX IF NOT EXISTS coins_first_seen ON coins (first_seen);
CREATE INDEX IF NOT EXISTS coins_created_at ON coins (created_at);
CREATE INDEX IF NOT EXISTS coins_creator ON coins (creator);

-- Price path of every coin with a snapshot
CREATE TABLE IF NOT EXISTS prices (
    mint TEXT, ts REAL, price REAL, PRIMARY KEY (mint, ts)
) WITHOUT ROWID;

-- What was known when a coin first showed traction, and what became of it.
-- settled: 0 = open, 1 = outcome measured, 2 = unusable because the bot was offline
CREATE TABLE IF NOT EXISTS snapshots (
    id INTEGER PRIMARY KEY, mint TEXT, ts REAL, points REAL, blocks TEXT, features TEXT,
    best_score REAL,
    max_multiple REAL, end_multiple REAL, exit_return REAL, settled INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS snapshots_mint ON snapshots (mint);
CREATE INDEX IF NOT EXISTS snapshots_settled ON snapshots (settled, ts);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY, mint TEXT, ts REAL, kind TEXT, price REAL, mcap REAL,
    liquidity REAL, score REAL, theme TEXT, reasons TEXT,
    peak_multiple REAL DEFAULT 1, last_multiple REAL DEFAULT 1, milestone REAL DEFAULT 1,
    max_multiple REAL, end_multiple REAL, exit_return REAL, settled INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS early_holders (
    mint TEXT, wallet TEXT, PRIMARY KEY (mint, wallet)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS wallets (
    wallet TEXT PRIMARY KEY, buys INTEGER, wins INTEGER, last_seen REAL
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
"""


class Storage:
    def __init__(self, path: str, winner_multiple: float = 5.0):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.winner_multiple = winner_multiple
        self.db = sqlite3.connect(path, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode = WAL")
        self.db.execute("PRAGMA synchronous = NORMAL")
        self.db.executescript(SCHEMA)

    @classmethod
    def copy_of(cls, path: str, winner_multiple: float) -> "Storage":
        """Private copy in memory, so a running bot is never blocked."""
        copy = cls(":memory:", winner_multiple)
        if Path(path).exists():
            original = sqlite3.connect(path, timeout=30)
            original.backup(copy.db)
            original.close()
        return copy

    def commit(self) -> None:
        self.db.commit()

    def close(self) -> None:
        self.db.commit()
        self.db.close()

    def _all(self, sql: str, *values) -> list:
        return self.db.execute(sql, values).fetchall()

    def _one(self, sql: str, *values) -> Optional[sqlite3.Row]:
        return self.db.execute(sql, values).fetchone()

    # -- coins ---------------------------------------------------------------

    def save_coin(self, coin: Coin) -> None:
        self.db.execute(
            """INSERT INTO coins VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT (mint) DO UPDATE SET
                 name = excluded.name, symbol = excluded.symbol, creator = excluded.creator,
                 created_at = excluded.created_at, migrated_at = excluded.migrated_at,
                 dev_pct = excluded.dev_pct, twitter = excluded.twitter,
                 telegram = excluded.telegram, website = excluded.website,
                 pair = excluded.pair, peak_mcap = max(peak_mcap, excluded.peak_mcap)""",
            (coin.mint, coin.name, coin.symbol, coin.source, coin.creator, coin.created_at,
             coin.first_seen, coin.migrated_at, coin.dev_pct, coin.twitter, coin.telegram,
             coin.website, coin.pair, coin.peak_mcap),
        )

    def load_coin(self, mint: str) -> Optional[Coin]:
        row = self._one("SELECT * FROM coins WHERE mint = ?", mint)
        return Coin(**dict(row)) if row else None

    def launches_since(self, ts: float) -> list:
        """Coins that were discovered within an hour of their launch, oldest first."""
        return self._all(
            """SELECT mint, name, symbol, creator, created_at,
                      trim(twitter || ' ' || telegram || ' ' || website) AS links FROM coins
               WHERE created_at >= ? AND first_seen - created_at < 3600 ORDER BY created_at""", ts
        )

    def count_coins(self, since: float = 0) -> int:
        return self._one("SELECT count(*) FROM coins WHERE first_seen >= ?", since)[0]

    def creator_record(self, creator: str, before: float) -> tuple:
        """(earlier launches, earlier winners) of this creator, as far as the bot saw them."""
        if not creator:
            return None, None
        launches = self._one(
            "SELECT count(*) FROM coins WHERE creator = ? AND first_seen < ?", creator, before
        )[0]
        wins = self._one(
            """SELECT count(DISTINCT c.mint) FROM coins c JOIN snapshots s ON s.mint = c.mint
               WHERE c.creator = ? AND s.settled = 1 AND s.ts < ? AND s.max_multiple >= ?""",
            creator, before, self.winner_multiple,
        )[0]
        return launches, wins

    # -- prices and outcomes -------------------------------------------------

    def add_price(self, mint: str, ts: float, price: float) -> None:
        self.db.execute("INSERT OR REPLACE INTO prices VALUES (?,?,?)", (mint, ts, price))

    def price_path(self, mint: str, start: float, end: float) -> list:
        return [tuple(row) for row in self._all(
            "SELECT ts, price FROM prices WHERE mint = ? AND ts BETWEEN ? AND ? ORDER BY ts",
            mint, start, end,
        )]

    def add_snapshot(self, mint: str, ts: float, points: float, blocks: list,
                     features: dict) -> int:
        return self.db.execute(
            "INSERT INTO snapshots (mint, ts, points, blocks, features) VALUES (?,?,?,?,?)",
            (mint, ts, points, json.dumps(blocks, ensure_ascii=False), json.dumps(features)),
        ).lastrowid

    def raise_best_score(self, snapshot_id: int, score: float) -> None:
        self.db.execute(
            "UPDATE snapshots SET best_score = max(coalesce(best_score, 0), ?) WHERE id = ?",
            (score, snapshot_id),
        )

    def best_scores(self, since: float) -> tuple:
        """
        Best score of every coin that passed the scam filter, highest first, and
        the number of hours these coins come from.
        """
        rows = self._all(
            """SELECT best_score, CAST(ts / 3600 AS INTEGER) FROM snapshots
               WHERE ts >= ? AND best_score IS NOT NULL ORDER BY best_score DESC""", since
        )
        return [row[0] for row in rows], len({row[1] for row in rows})

    def open_rows(self, table: str) -> list:
        """Snapshots or alerts whose outcome has not been measured yet."""
        assert table in ("snapshots", "alerts")
        return self._all(f"SELECT * FROM {table} WHERE settled = 0")

    def settle(self, table: str, row_id: int, outcome: Optional[Outcome]) -> None:
        assert table in ("snapshots", "alerts")
        values = (
            (None, None, None, 2) if outcome is None
            else (outcome.max_multiple, outcome.end_multiple, outcome.exit_return, 1)
        )
        self.db.execute(
            f"""UPDATE {table} SET max_multiple = ?, end_multiple = ?, exit_return = ?,
                settled = ? WHERE id = ?""", (*values, row_id)
        )

    def settled_snapshots(self, since: float = 0) -> list:
        """Finished candidates, oldest first, with their features as a dict."""
        rows = self._all(
            """SELECT s.*, c.name, c.symbol FROM snapshots s LEFT JOIN coins c ON c.mint = s.mint
               WHERE s.settled = 1 AND s.ts >= ? ORDER BY s.ts""", since
        )
        return [
            {**dict(row), "features": json.loads(row["features"]),
             "blocks": json.loads(row["blocks"])}
            for row in rows
        ]

    # -- alerts --------------------------------------------------------------

    def add_alert(self, coin: Coin, ts: float, kind: str, theme: str) -> None:
        self.db.execute(
            """INSERT INTO alerts
                 (mint, ts, kind, price, mcap, liquidity, score, theme, reasons)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (coin.mint, ts, kind, coin.market.price, coin.market.mcap, coin.market.liquidity,
             coin.card.score, theme, json.dumps(coin.card.reasons, ensure_ascii=False)),
        )

    def follow_alert(self, coin: Coin, last_multiple: float) -> None:
        self.db.execute(
            """UPDATE alerts SET last_multiple = ?, peak_multiple = ?, milestone = ?
               WHERE mint = ? AND ts = ?""",
            (last_multiple, coin.alert_peak, coin.milestone, coin.mint, coin.alerted_at),
        )

    def alerts(self, since: float = 0) -> list:
        """Newest first."""
        return self._all(
            """SELECT a.*, c.name, c.symbol FROM alerts a LEFT JOIN coins c ON c.mint = a.mint
               WHERE a.ts >= ? ORDER BY a.ts DESC""", since
        )

    # -- wallets -------------------------------------------------------------

    def add_early_holders(self, mint: str, wallets: list) -> None:
        self.db.executemany(
            "INSERT OR IGNORE INTO early_holders VALUES (?,?)", [(mint, w) for w in wallets]
        )

    def credit_holders(self, mint: str, won: Optional[bool], ts: float) -> None:
        """Move the result of a finished coin into the record of its early holders."""
        if won is not None:
            self.db.execute(
                """INSERT INTO wallets
                   SELECT wallet, 1, ?, ? FROM early_holders WHERE mint = ?
                   ON CONFLICT (wallet) DO UPDATE SET
                     buys = buys + 1, wins = wins + excluded.wins,
                     last_seen = excluded.last_seen""",
                (int(won), ts, mint),
            )
        self.db.execute("DELETE FROM early_holders WHERE mint = ?", (mint,))

    def wallet_records(self, min_buys: int, min_wins: int) -> list:
        return self._all(
            "SELECT * FROM wallets WHERE buys >= ? AND wins >= ?", min_buys, min_wins
        )

    # -- housekeeping --------------------------------------------------------

    def get_meta(self, key: str, default: Any = None) -> Any:
        row = self._one("SELECT value FROM meta WHERE key = ?", key)
        return json.loads(row[0]) if row else default

    def set_meta(self, key: str, value: Any) -> None:
        self.db.execute("INSERT OR REPLACE INTO meta VALUES (?,?)", (key, json.dumps(value)))

    def prune(self, now: float, horizon_seconds: float) -> None:
        """Forget what is no longer needed. Snapshots and alerts are kept for good."""
        self.db.execute("DELETE FROM prices WHERE ts < ?", (now - horizon_seconds - 7200,))
        self.db.execute(
            """DELETE FROM coins WHERE first_seen < ? AND mint NOT IN (SELECT mint FROM snapshots)
               AND mint NOT IN (SELECT mint FROM alerts)""", (now - 3 * DAY,)
        )
        self.db.execute(
            "DELETE FROM wallets WHERE buys < 3 AND last_seen < ?", (now - 14 * DAY,)
        )
