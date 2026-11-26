"""
ICT 15m FVG + 1m BOS – Python-Backtest von ICT_15m_FVG_1m_BOS.pine

Bildet die Strategie Kerze für Kerze auf 1-Minuten-Daten nach, inklusive der
Teile des TradingView-Brokeremulators, die sie benutzt:

- 15m-Daten wie request.security(..., lookahead_on) mit [1]: jede 1m-Kerze
  sieht die Werte der letzten abgeschlossenen 15m-Kerze.
- Orders werden bei Kerzenschluss gesetzt und ab der nächsten Kerze ausgeführt.
- Kursweg innerhalb einer Kerze: Open -> näheres Extrem -> anderes Extrem -> Close.
- Limit-Orders füllen erst, wenn der Kurs 1 Tick durch das Limit läuft
  (backtest_fill_limits_assumption = 1); Stop-Orders mit 1 Tick Slippage.
- Kommission pro Kontrakt und Seite.

Umgesetzt sind die Standardeinstellungen des Skripts (Trend "Struktur",
FVG ungültig bei 15m-Schluss, BOS per Schlusskurs, SL am Setup-Extrem, kein
Break-even, keine Session), dazu feste Kontraktzahl. SMT ist nur ein Bonus-
Kennzeichen ohne Einfluss auf die Trades ("Nur Setups mit SMT" ist aus) und
wird nicht berechnet.
"""

import argparse
import math
import sys
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "atr_breakout"))
import data as datasrc  # noqa: E402

NAN = math.nan


@dataclass
class Params:
    """Inputs und strategy()-Eigenschaften des Pine-Skripts."""
    qty: int = 4                    # Feste Kontrakte
    tick: float = 0.25              # MNQ
    point_value: float = 2.0        # MNQ: 2 USD pro Punkt
    initial_capital: float = 50_000.0
    commission: float = 0.75        # USD pro Kontrakt und Seite
    slippage_ticks: int = 1
    limit_ticks: int = 1            # backtest_fill_limits_assumption
    htf_minutes: int = 15
    htf_piv: int = 3
    htf_min_ticks: int = 4
    max_zones: int = 30
    ltf_piv: int = 2
    ltf_min_ticks: int = 0
    bos_fvg_bars: int = 3
    arm_timeout: int = 45
    pend_bars: int = 30
    sl_buf_ticks: int = 2
    max_sl_ticks: int = 0
    tp1_r: float = 1.0
    tp1_pct: float = 50.0
    tp2_r: float = 2.0
    be_after_tp1: bool = False      # "SL nach TP1 auf Break-even"


# ----------------------------------------------------------------------------
# Daten
# ----------------------------------------------------------------------------

def load_dukascopy_minutes(instrument, start, end, tick, scale=1000.0):
    """1m-Bid-Kerzen aus dem Dukascopy-Cache (geladen mit download_minutes),
    auf das Tick-Raster des Futures gerundet. Kerzen ohne Volumen entfallen."""
    cache = datasrc.CACHE_DIR / "dukascopy" / instrument
    frames = []
    d = start
    while d <= end:
        f = cache / f"{d.year}/{d.month - 1:02d}/{d.day:02d}/BID_candles_min_1.bi5"
        if f.exists() and f.stat().st_size:
            df = datasrc._parse_bi5_candles(f.read_bytes(), datetime(d.year, d.month, d.day), scale)
            frames.append(df[df["volume"] > 0])
        d += timedelta(days=1)
    if not frames:
        raise RuntimeError(f"Keine {instrument}-Minutendaten im Cache.")
    df = pd.concat(frames).sort_index()
    df = df[~df.index.duplicated(keep="last")]
    out = (df[["open", "high", "low", "close"]] / tick).round() * tick
    return out


def download_minutes(instrument, start, end):
    """Lädt fehlende Tagesdateien mit Minutenkerzen (eine Abfrage pro Tag)."""
    base = f"https://datafeed.dukascopy.com/datafeed/{instrument}"
    cache = datasrc.CACHE_DIR / "dukascopy" / instrument
    today = date.today()
    d = end
    while d >= start:
        if d.weekday() != 5:
            path = f"{d.year}/{d.month - 1:02d}/{d.day:02d}/BID_candles_min_1.bi5"
            if not (cache / path).exists():
                raw = datasrc._get_cached(f"{base}/{path}", cache / path, d < today)
                if raw is None and d < today:
                    (cache / path).parent.mkdir(parents=True, exist_ok=True)
                    (cache / path).write_bytes(b"")
        d -= timedelta(days=1)


# ----------------------------------------------------------------------------
# Indikatoren
# ----------------------------------------------------------------------------

def pivots(values, n, high):
    """ta.pivothigh/-low(src, n, n): Wert am Bestätigungsbar (n Kerzen später).
    Bei gleichen Werten gilt der linke als Pivot."""
    out = np.full(len(values), NAN)
    for k in range(2 * n, len(values)):
        p = values[k - n]
        left = values[k - 2 * n:k - n]
        right = values[k - n + 1:k + 1]
        if high:
            ok = (left < p).all() and (right <= p).all()
        else:
            ok = (left > p).all() and (right >= p).all()
        if ok:
            out[k] = p
    return out


def htf_frame(bars, p):
    """f_htf() auf 15m-Kerzen; Rückgabe pro 15m-Kerze (noch ohne [1]-Versatz)."""
    bucket = bars.index.floor(f"{p.htf_minutes}min")
    g = bars.groupby(bucket).agg(high=("high", "max"), low=("low", "min"), close=("close", "last"))
    h, lo, c = (g[k].to_numpy(float) for k in ("high", "low", "close"))
    n = len(g)
    ph, pl = pivots(h, p.htf_piv, True), pivots(lo, p.htf_piv, False)
    min_gap = p.htf_min_ticks * p.tick
    trs = np.zeros(n, dtype=int)
    sw_h = sw_l = NAN
    tr = 0
    for k in range(n):
        if not math.isnan(ph[k]):
            sw_h = ph[k]
        if not math.isnan(pl[k]):
            sw_l = pl[k]
        if not math.isnan(sw_h) and c[k] > sw_h:
            tr, sw_h = 1, NAN
        if not math.isnan(sw_l) and c[k] < sw_l:
            tr, sw_l = -1, NAN
        trs[k] = tr
    bull = np.zeros(n, dtype=bool)
    bear = np.zeros(n, dtype=bool)
    bull[2:] = (lo[2:] > h[:-2]) & (lo[2:] - h[:-2] >= min_gap)
    bear[2:] = (h[2:] < lo[:-2]) & (lo[:-2] - h[2:] >= min_gap)
    return g.index, h, lo, c, trs, bull, bear, bucket


# ----------------------------------------------------------------------------
# Backtest
# ----------------------------------------------------------------------------

class Zone:
    __slots__ = ("top", "bot", "dir", "hit", "touched")

    def __init__(self, top, bot, d):
        self.top, self.bot, self.dir = top, bot, d
        self.hit = self.touched = False


def run(bars, p, trade_from=None, trade_to=None):
    """trade_from/trade_to: wie "Backtest-Zeitraum begrenzen" – neue Setups nur
    in diesem Zeitraum, die Kurshistorie davor dient nur dem Warm-up."""
    t = bars.index
    t_ns = t.as_unit("ns").asi8
    lo_ns = -2**62 if trade_from is None else trade_from.value
    hi_ns = 2**62 if trade_to is None else trade_to.value
    o, h, lo, c = (bars[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    n = len(bars)
    tick, pv = p.tick, p.point_value
    slip = p.slippage_ticks * tick
    lim = p.limit_ticks * tick

    # 15m-Werte der jeweils letzten abgeschlossenen 15m-Kerze
    hidx, hh, hl, hc, htr, hbull, hbear, bucket = htf_frame(bars, p)
    k = hidx.get_indexer(bucket)
    k1 = k - 1
    has1, has3 = k1 >= 0, k - 3 >= 0
    h_tr = np.where(has1, htr[np.maximum(k1, 0)], 0)
    h_bull = has1 & hbull[np.maximum(k1, 0)]
    h_bear = has1 & hbear[np.maximum(k1, 0)]
    h_close = np.where(has1, hc[np.maximum(k1, 0)], NAN)
    h_low1 = np.where(has1, hl[np.maximum(k1, 0)], NAN)
    h_high1 = np.where(has1, hh[np.maximum(k1, 0)], NAN)
    h_high3 = np.where(has3, hh[np.maximum(k - 3, 0)], NAN)
    h_low3 = np.where(has3, hl[np.maximum(k - 3, 0)], NAN)
    new_htf = np.r_[has1[0], (k1[1:] != k1[:-1]) & has1[1:]]

    ph1, pl1 = pivots(h, p.ltf_piv, True), pivots(lo, p.ltf_piv, False)
    ltf_gap = p.ltf_min_ticks * tick
    l_bull = np.zeros(n, dtype=bool)
    l_bear = np.zeros(n, dtype=bool)
    l_bull[2:] = (lo[2:] > h[:-2]) & (lo[2:] - h[:-2] >= ltf_gap)
    l_bear[2:] = (h[2:] < lo[:-2]) & (lo[:-2] - h[2:] >= ltf_gap)

    zones = []
    ph_b = pl_b = NAN
    ph_bbar = pl_bbar = None
    state, s_dir = 0, 0
    zone_bar = ext = ext_bar = None
    bos, bos_bar, bos_lvl_bar, block_bar = False, None, None, -1
    lf_top = lf_bot = NAN
    lf_bar = None
    trend_prev = 0

    # Trade-Zustand (Skript)
    e_px = sl_px = t1_px = t2_px = risk_pts = NAN
    t1_hit, pend_bar, n_con, q1, q2, ct_base = False, None, 0, 0, 0, 0
    # Brokerzustand
    pend = None                    # dict(dir, qty, limit) – wartende Entry-Order
    exits = []                     # [qty, tp] je Exit-Order; Stop gemeinsam
    pos_dir, pos_qty, pos_px = 0, 0, NAN
    closed = []                    # geschlossene Trades (TradingView: jeder Teil-Exit)
    realized = 0.0
    equity = np.empty(n)
    equity_low = np.empty(n)
    setups, missed = [], 0

    def fill_entry(px, i):
        nonlocal pend, pos_dir, pos_qty, pos_px
        pos_dir, pos_qty, pos_px = pend["dir"], pend["qty"], px
        pend = None

    def close_qty(qn, px, i, reason):
        nonlocal pos_qty, realized
        comm = 2 * p.commission * qn
        pnl = (px - pos_px) * pos_dir * qn * pv - comm
        realized += pnl
        closed.append({"exit_time": t[i], "dir": pos_dir, "qty": qn, "entry": pos_px, "exit": px,
                       "pnl_usd": pnl, "commission": comm, "reason": reason})
        pos_qty -= qn

    def process_bar(i):
        """Orders entlang des angenommenen Kurswegs der Kerze ausführen."""
        nonlocal exits
        oi, hi, li, ci = o[i], h[i], lo[i], c[i]
        path = [oi, hi, li, ci] if hi - oi < oi - li else [oi, li, hi, ci]

        def at_open(px):
            if pend is not None and pos_qty == 0:
                if pend["dir"] == 1 and px <= pend["limit"] - lim or pend["dir"] == -1 and px >= pend["limit"] + lim:
                    fill_entry(px, i)
            if pos_qty > 0:
                exits_at_price(px, True)

        def exits_at_price(px, gap):
            nonlocal exits
            d = pos_dir
            if (d == 1 and px <= sl_px) or (d == -1 and px >= sl_px):
                close_qty(pos_qty, px - d * slip, i, "SL")
                exits = []
                return
            keep = []
            for q, tp in exits:
                if (d == 1 and px >= tp + lim) or (d == -1 and px <= tp - lim):
                    close_qty(q, px if gap else tp, i, "TP")
                else:
                    keep.append([q, tp])
            exits = keep

        at_open(oi)
        for a, b in zip(path, path[1:]):
            while a != b:
                up = b > a
                cand = []          # (Auslösepreis, Art)
                if pend is not None and pos_qty == 0:
                    if pend["dir"] == 1 and not up:
                        cand.append((pend["limit"] - lim, "entry"))
                    if pend["dir"] == -1 and up:
                        cand.append((pend["limit"] + lim, "entry"))
                if pos_qty > 0:
                    d = pos_dir
                    if (d == 1 and not up) or (d == -1 and up):
                        cand.append((sl_px, "sl"))
                    for q, tp in exits:
                        if (d == 1 and up) or (d == -1 and not up):
                            cand.append((tp + lim if d == 1 else tp - lim, "tp"))
                cand = [x for x in cand if (a < x[0] <= b if up else b <= x[0] < a)]
                if not cand:
                    break
                lvl, kind = min(cand, key=lambda x: x[0]) if up else max(cand, key=lambda x: x[0])
                if kind == "entry":
                    fill_entry(pend["limit"], i)
                else:
                    exits_at_price(lvl, False)
                a = lvl

    for i in range(n):
        # ---- Brokeremulator: Ausführungen innerhalb der Kerze
        if pend is not None or pos_qty > 0:
            process_bar(i)

        # ---- Skript bei Kerzenschluss
        trend = int(h_tr[i])
        in_date = lo_ns <= t_ns[i] <= hi_ns
        if not math.isnan(ph1[i]):
            ph_b, ph_bbar = ph1[i], i - p.ltf_piv
        if not math.isnan(pl1[i]):
            pl_b, pl_bbar = pl1[i], i - p.ltf_piv

        if new_htf[i]:
            zones = [z for z in zones if not ((z.dir == 1 and h_close[i] < z.bot) or (z.dir == -1 and h_close[i] > z.top))]
            if h_bull[i]:
                zones.append(Zone(h_low1[i], h_high3[i], 1))
            if h_bear[i]:
                zones.append(Zone(h_low3[i], h_high1[i], -1))
            if len(zones) > p.max_zones:
                zones = zones[-p.max_zones:]

        in_zone = False
        for z in zones:
            z.hit = z.dir == trend and lo[i] <= z.top and h[i] >= z.bot
            in_zone = in_zone or z.hit

        if state == 2:
            if pos_qty != 0 or len(closed) > ct_base:
                state = 3
            else:
                ran = h[i] >= t1_px if s_dir == 1 else lo[i] <= t1_px
                expired = i - pend_bar >= p.pend_bars
                if ran or expired or trend != s_dir:
                    pend, exits = None, []
                    state = 0
                    missed += 1

        if state == 3:
            if pos_qty == 0:
                exits = []
                part = closed[ct_base:]
                sum_px = sum((x["exit"] - x["entry"]) * x["dir"] * x["qty"] for x in part)
                usd = sum(x["pnl_usd"] for x in part)
                q_tot = sum(x["qty"] for x in part)
                r = sum_px / (risk_pts * q_tot) if q_tot else 0.0
                h1 = t1_hit or any((x["exit"] >= t1_px) if x["dir"] == 1 else (x["exit"] <= t1_px) for x in part)
                h2 = any((x["exit"] >= t2_px) if x["dir"] == 1 else (x["exit"] <= t2_px) for x in part)
                setups[-1].update({"exit_time": t[i], "r": r, "pnl_usd": usd, "tp1": h1, "tp2": h2,
                                   "fill": part[0]["entry"] if part else NAN})
                state = 0
            elif not t1_hit and (pos_qty < n_con if q1 > 0 else (h[i] >= t1_px if s_dir == 1 else lo[i] <= t1_px)):
                t1_hit = True
                if p.be_after_tp1 and q2 > 0:
                    sl_px = e_px        # Stop der Restposition auf den Entry-Preis, ab der nächsten Kerze

        if state == 1:
            for z in zones:
                if z.hit:
                    z.touched = True
            if in_zone:
                zone_bar = i
            any_touched = any(z.touched and z.dir == s_dir for z in zones)
            if trend != s_dir or not any_touched or i - zone_bar > p.arm_timeout:
                state = 0
                for z in zones:
                    z.touched = False
            else:
                x_now = lo[i] if s_dir == 1 else h[i]
                if (x_now < ext) if s_dir == 1 else (x_now > ext):
                    ext, ext_bar = x_now, i
                    bos, block_bar = False, -1
                    lf_top = lf_bot = NAN
                    lf_bar = None
                if not math.isnan(lf_top) and (c[i] < lf_bot if s_dir == 1 else c[i] > lf_top):
                    lf_top = lf_bot = NAN
                    lf_bar = None
                if (l_bull[i] if s_dir == 1 else l_bear[i]) and i - 2 >= ext_bar:
                    lf_top = lo[i] if s_dir == 1 else lo[i - 2]
                    lf_bot = h[i - 2] if s_dir == 1 else h[i]
                    lf_bar = i
                lvl = ph_b if s_dir == 1 else pl_b
                lvl_bar = ph_bbar if s_dir == 1 else pl_bbar
                if (not bos and not math.isnan(lvl) and lvl_bar > block_bar
                        and (lvl > ext if s_dir == 1 else lvl < ext)):
                    if c[i] > lvl if s_dir == 1 else c[i] < lvl:
                        bos, bos_bar, bos_lvl_bar = True, i, lvl_bar
                if bos and not math.isnan(lf_top) and lf_bar <= bos_bar + p.bos_fvg_bars:
                    ent = lf_top if s_dir == 1 else lf_bot
                    stp = ext - s_dir * p.sl_buf_ticks * tick
                    rk = (ent - stp) * s_dir
                    tp1 = round((ent + s_dir * rk * p.tp1_r) / tick) * tick
                    tp2 = round((ent + s_dir * rk * p.tp2_r) / tick) * tick
                    qn = p.qty
                    if rk <= 0:
                        skip = "ungültiges Risiko"
                    elif p.max_sl_ticks > 0 and rk > p.max_sl_ticks * tick:
                        skip = "SL zu gross"
                    elif not in_date:
                        skip = "ausserhalb des Zeitraums"
                    elif c[i] >= tp1 if s_dir == 1 else c[i] <= tp1:
                        skip = "TP1 schon erreicht"
                    else:
                        skip = ""
                    if skip == "":
                        state = 2
                        e_px, sl_px, risk_pts, t1_px, t2_px = ent, stp, rk, tp1, tp2
                        t1_hit, pend_bar, n_con = False, i, qn
                        q1 = min(qn, math.floor(qn * p.tp1_pct / 100))
                        q2 = qn - q1
                        ct_base = len(closed)
                        zones = [z for z in zones if not (z.touched and z.dir == s_dir)]
                        pend = {"dir": s_dir, "qty": qn, "limit": ent}
                        exits = [[q, tp] for q, tp in ((q1, tp1), (q2, tp2)) if q > 0]
                        setups.append({"setup_time": t[i], "dir": s_dir, "entry": ent, "sl": stp, "tp1_px": tp1,
                                       "tp2_px": tp2, "risk_pts": rk, "qty": qn})
                    else:
                        state = 0
                        for z in zones:
                            z.touched = False
                elif bos and i >= bos_bar + p.bos_fvg_bars:
                    bos, block_bar = False, bos_lvl_bar

        if state == 0 and in_zone and in_date:
            state, s_dir = 1, trend
            zone_bar, ext, ext_bar = i, (lo[i] if trend == 1 else h[i]), i
            bos, block_bar = False, -1
            lf_top = lf_bot = NAN
            lf_bar = None
            for z in zones:
                if z.hit:
                    z.touched = True

        open_pnl = (c[i] - pos_px) * pos_dir * pos_qty * pv if pos_qty else 0.0
        worst = (lo[i] if pos_dir == 1 else h[i]) if pos_qty else 0.0
        equity[i] = p.initial_capital + realized + open_pnl
        equity_low[i] = p.initial_capital + realized + ((worst - pos_px) * pos_dir * pos_qty * pv if pos_qty else 0.0)

    st = pd.DataFrame(setups)
    return st, pd.DataFrame(closed), pd.Series(equity, t), pd.Series(equity_low, t), missed


# ----------------------------------------------------------------------------
# Auswertung
# ----------------------------------------------------------------------------

def report(setups, closed, eq, eq_low, missed, p, start, end):
    done = setups.dropna(subset=["r"]) if "r" in setups else setups.iloc[0:0]
    done = done[(done.setup_time >= start) & (done.setup_time < end)]
    seg = (eq.index >= start) & (eq.index < end)
    e, el = eq[seg], eq_low[seg]
    base = float(e.iloc[0]) if len(e) else p.initial_capital
    peak = e.cummax()
    dd_usd = float((np.minimum(e, el) - peak).min()) if len(e) else 0.0
    wins = done[done.pnl_usd > 0]
    losses = done[done.pnl_usd <= 0]
    tr = closed[(closed.exit_time >= start) & (closed.exit_time < end)] if len(closed) else closed
    gp = tr.pnl_usd[tr.pnl_usd > 0].sum() if len(tr) else 0.0
    gl = -tr.pnl_usd[tr.pnl_usd <= 0].sum() if len(tr) else 0.0
    net = float(done.pnl_usd.sum())
    out = {
        "Setups mit Fill": len(done),
        "Verfallene Limit-Orders": missed,
        "Gewinn-Setups (netto > 0)": f"{len(wins)} ({len(wins) / len(done) * 100:.1f} %)" if len(done) else "–",
        "TP1 erreicht": f"{done.tp1.mean() * 100:.1f} %" if len(done) else "–",
        "TP2 erreicht": f"{done.tp2.mean() * 100:.1f} %" if len(done) else "–",
        "Ø R pro Setup (vor Kommission)": f"{done.r.mean():.3f}" if len(done) else "–",
        "Σ R": f"{done.r.sum():.1f}" if len(done) else "–",
        "Nettogewinn USD": f"{net:,.0f}",
        "Ø Gewinn / Ø Verlust USD": (f"{wins.pnl_usd.mean():,.0f} / {losses.pnl_usd.mean():,.0f}"
                                    if len(wins) and len(losses) else "–"),
        "Grösster Gewinn / Verlust USD": (f"{done.pnl_usd.max():,.0f} / {done.pnl_usd.min():,.0f}" if len(done) else "–"),
        "Profit-Faktor (TradingView, je Teil-Exit)": f"{gp / gl:.2f}" if gl > 0 else "–",
        "Max. Drawdown USD (intrabar)": f"{dd_usd:,.0f}",
        "Ø SL-Abstand Punkte": f"{done.risk_pts.mean():.1f}" if len(done) else "–",
        "Kommission USD": f"{tr.commission.sum():,.0f}" if len(tr) else "0",
        "Konto Start → Ende USD": f"{base:,.0f} → {float(e.iloc[-1]):,.0f}" if len(e) else "–",
    }
    return out, done


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", default="2025-12-01", help="Testbeginn (UTC)")
    ap.add_argument("--end", default="2026-11-26", help="Testende exklusiv (UTC)")
    ap.add_argument("--warmup-days", type=int, default=10)
    ap.add_argument("--qty", type=int, default=4, help="Feste Kontrakte")
    ap.add_argument("--commission", type=float, default=0.75)
    ap.add_argument("--be", action="store_true", help="SL nach TP1 auf Break-even")
    ap.add_argument("--instrument", default="USATECHIDXUSD", help="Dukascopy-Instrument (Nasdaq 100)")
    ap.add_argument("--csv", help="eigene 1m-Daten (time,open,high,low,close), z. B. TradingView-Export von MNQ1!")
    ap.add_argument("--download", action="store_true", help="fehlende Dukascopy-Tage laden")
    ap.add_argument("--out", default=str(datasrc.CACHE_DIR / "results_ict"))
    args = ap.parse_args()

    p = Params(qty=args.qty, commission=args.commission, be_after_tp1=args.be)
    start, end = pd.Timestamp(args.start, tz="UTC"), pd.Timestamp(args.end, tz="UTC")
    first = (start - pd.Timedelta(days=args.warmup_days)).date()
    if args.csv:
        bars = datasrc.load_ohlc_csv(args.csv)
    else:
        if args.download:
            download_minutes(args.instrument, first, (end - pd.Timedelta(days=1)).date())
        bars = load_dukascopy_minutes(args.instrument, first, (end - pd.Timedelta(days=1)).date(), p.tick)
    bars = bars[(bars.index >= pd.Timestamp(first, tz="UTC")) & (bars.index < end)]
    print(f"1m-Kerzen: {len(bars):,} von {bars.index[0]:%d.%m.%Y %H:%M} bis {bars.index[-1]:%d.%m.%Y %H:%M} UTC")

    setups, closed, eq, eq_low, missed = run(bars, p, start, end)
    stats, done = report(setups, closed, eq, eq_low, missed, p, start, end)
    print(f"\n=== ICT 15m FVG + 1m BOS | {p.qty} MNQ | {start:%d.%m.%Y} – {end:%d.%m.%Y} ===")
    for k, v in stats.items():
        print(f"  {k:<44} {v}")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    done.to_csv(out / "setups.csv", index=False)
    closed.to_csv(out / "trades.csv", index=False)
    eq.resample("1D").last().dropna().to_frame("equity_usd").to_csv(out / "equity_daily.csv")
    if len(done):
        m = done.set_index("exit_time").pnl_usd.resample("ME").agg(["sum", "count"])
        m.index = m.index.strftime("%Y-%m")
        m.columns = ["Netto USD", "Setups"]
        m.to_csv(out / "monatlich.csv")
        print("\nMonate:")
        print(m.to_string())


if __name__ == "__main__":
    main()
