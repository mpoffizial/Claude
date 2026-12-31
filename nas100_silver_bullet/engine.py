"""Silver-Bullet-Regeln aus dem Pine-Skript v1.0, 1:1 auf 1-Minuten-OHLC nachgebaut.

Eingabe: DataFrame je New-Yorker Handelstag mit Spalten min (Startminute seit 00:00 NY), o, h, l, c.
Der Fill-Teil bildet den TradingView-Broker-Emulator ohne Bar Magnifier nach.
"""
from dataclasses import dataclass
from math import floor, ceil

TICK, POINT_VALUE, RR, BODY_LEN = 0.25, 2.0, 2.0, 20
RANGE_START, RANGE_END, SWEEP_END = 570, 600, 660
SIGNAL_END, ENTRY_END, FLAT_MIN = 675, 685, 689


@dataclass(frozen=True)
class Rules:
    sweep_ticks: int = 1
    reclaim_bars: int = 5
    fvg_bars: int = 15
    min_gap_ticks: int = 4
    disp_mult: float = 1.5
    pend_bars: int = 10
    sl_ticks: int = 2
    max_risk: float = 80.0
    # Nur Risikopuffer (bleibt im Kosten-Stress unverändert, damit dieselben Setups verglichen werden)
    buf_comm: float = 0.75
    buf_slip: int = 2


@dataclass(frozen=True)
class Costs:
    comm: float = 0.75      # USD je Seite
    slip: int = 2           # Ticks auf Stop-/Marktorders
    verify: int = 1         # Ticks, die der Kurs über ein Limit hinauslaufen muss


def is_holiday(y, m, d, wd):
    """wd: Montag=0 ... Sonntag=6. Reguläre US-Börsenfeiertage."""
    mon, thu, fri = wd == 0, wd == 3, wd == 4
    return any((
        m == 1 and (d == 1 or (d == 2 and mon)),
        m == 1 and mon and 15 <= d <= 21,
        m == 2 and mon and 15 <= d <= 21,
        m == 5 and mon and d >= 25,
        y >= 2022 and m == 6 and (d == 19 or (d == 20 and mon) or (d == 18 and fri)),
        m == 7 and (d == 4 or (d == 5 and mon) or (d == 3 and fri)),
        m == 9 and mon and d <= 7,
        m == 11 and thu and 22 <= d <= 28,
        m == 12 and (d == 25 or (d == 26 and mon) or (d == 24 and fri)),
    ))


def is_half_day(m, d, wd):
    return (m == 11 and wd == 4 and 23 <= d <= 29) or (m == 7 and d == 3 and wd <= 3) \
        or (m == 12 and d == 24 and wd <= 3)


def find_setup(mins, o, h, l, c, r: Rules):
    """Liefert (reason, setup). setup ist None, wenn keine Order entsteht."""
    rng = [i for i, m in enumerate(mins) if RANGE_START <= m < RANGE_END]
    if len(rng) != 30:
        return "Range-Daten unvollständig", None
    rh, rl = max(h[i] for i in rng), min(l[i] for i in rng)
    body = [abs(a - b) for a, b in zip(c, o)]
    state, d, breach, reclaim, ext = "breach", 0, None, None, None
    for i in range(rng[-1] + 1, len(mins)):
        m, cm = mins[i], mins[i] + 1
        hit_lo = l[i] <= rl - r.sweep_ticks * TICK
        hit_hi = h[i] >= rh + r.sweep_ticks * TICK
        if state == "breach":
            if m >= SWEEP_END:
                return "Kein Durchbruch bis 11:00", None
            if hit_lo and hit_hi:
                return "Beide Seiten in einer Kerze", None
            if hit_lo or hit_hi:
                d, breach, state = (1 if hit_lo else -1), i, "reclaim"
                ext = l[i] if hit_lo else h[i]
            elif cm >= SWEEP_END:
                return "Kein Durchbruch bis 11:00", None
        opp = hit_hi if d == 1 else hit_lo
        if state == "reclaim":
            if i > breach:
                ext = min(ext, l[i]) if d == 1 else max(ext, h[i])
            if m >= SWEEP_END:
                return "Kein Rückschluss bis 11:00", None
            if opp:
                return "Gegenseite vor Rückschluss", None
            if (c[i] > rl) if d == 1 else (c[i] < rh):
                reclaim, state = i, "fvg"
                continue
            if i - breach + 1 >= r.reclaim_bars:
                return "Ausbruch ohne Rückschluss", None
            if cm >= SWEEP_END:
                return "Kein Rückschluss bis 11:00", None
        elif state == "fvg":
            if (l[i] < ext) if d == 1 else (h[i] > ext):
                return "Neues Extrem nach Sweep", None
            if opp:
                return "Gegenseite vor Signal", None
            if cm > SIGNAL_END:
                return "Kein FVG in der Frist", None
            glo, ghi = (h[i - 2], l[i]) if d == 1 else (h[i], l[i - 2])
            seq = i - reclaim >= 2 and mins[i] - mins[i - 2] == 2
            avg = sum(body[i - 1 - BODY_LEN:i - 1]) / BODY_LEN     # 20 Kerzen vor C2
            c2 = (c[i - 1] - o[i - 1]) * d > 0
            if seq and ghi - glo >= r.min_gap_ticks * TICK and c2 and body[i - 1] >= r.disp_mult * avg:
                mid = (glo + ghi) / 2
                entry = (floor(mid / TICK + 1e-6) if d == 1 else ceil(mid / TICK - 1e-6)) * TICK
                sl = ext - d * r.sl_ticks * TICK
                risk_pts = abs(entry - sl)
                tp = entry + d * RR * risk_pts
                risk = risk_pts * POINT_VALUE + 2 * (r.buf_comm + r.buf_slip * TICK * POINT_VALUE)
                if risk > r.max_risk:
                    return "Verworfen: Risiko zu hoch", None
                if (max(h[i], h[i - 1]) >= tp) if d == 1 else (min(l[i], l[i - 1]) <= tp):
                    return "Verworfen: Ziel schon erreicht", None
                return "Order", dict(i=i, dir=d, entry=entry, sl=sl, tp=tp, risk_pts=risk_pts, rh=rh, rl=rl)
            if i - reclaim >= r.fvg_bars or cm >= SIGNAL_END:
                return "Kein FVG in der Frist", None
    return "Daten enden vorzeitig", None


def simulate(mins, o, h, l, c, s, r: Rules, k: Costs):
    """Orderlauf ab der Kerze NACH dem Signal. Liefert (reason, trade|None)."""
    d, e, sl, tp = s["dir"], s["entry"], s["sl"], s["tp"]
    # Short wird gespiegelt, damit nur die Long-Logik existiert.
    O = [d * x for x in o]
    H = [d * x for x in (h if d == 1 else l)]
    L = [d * x for x in (l if d == 1 else h)]
    E, S, T = d * e, d * sl, d * tp
    top = d * (s["rh"] if d == 1 else s["rl"])
    v, slip = k.verify * TICK, k.slip * TICK
    fill = None
    for i in range(s["i"] + 1, len(mins)):
        cm = mins[i] + 1
        if L[i] <= E - v:
            fill = min(O[i], E)
            break
        if L[i] <= S:
            return "Storno: SL vor Fill", None
        if H[i] >= T:
            return "Storno: Ziel vor Fill", None
        if H[i] >= top + r.sweep_ticks * TICK:
            return "Storno: Gegenseite vor Fill", None
        if i - s["i"] >= r.pend_bars or cm >= ENTRY_END:
            return "Storno: verfallen", None
    if fill is None:
        return "Storno: Datenende", None
    fi, amb, ex, kind = i, H[i] >= T, None, None
    if L[i] <= S:                                   # SL ist ab Fill aktiv
        ex, kind = min(S, fill) - slip, "SL"
    j = i
    while ex is None:
        flat = mins[j] + 1 >= FLAT_MIN              # Entscheidung zum Schluss von Kerze j
        j += 1
        if j >= len(mins):
            j -= 1
            ex, kind = d * c[j] - slip, "Datenende"
            break
        if flat:
            ex, kind = O[j] - slip, "ZEIT"
        elif O[j] <= S:
            ex, kind = O[j] - slip, "SL"
        elif O[j] >= T + v:
            ex, kind = O[j], "TP"
        else:
            hs, ht = L[j] <= S, H[j] >= T + v
            if hs and ht:
                amb = True
                kind = "TP" if H[j] - O[j] < O[j] - L[j] else "SL"
            elif hs or ht:
                kind = "SL" if hs else "TP"
            if kind:
                ex = S - slip if kind == "SL" else T
    pnl = (ex - fill) * POINT_VALUE - 2 * k.comm
    worst = (S - slip - fill) * POINT_VALUE - 2 * k.comm
    return kind, dict(fill_i=fi, exit_i=j, fill=d * fill, exit=d * ex, kind=kind, ambiguous=amb,
                      pnl=pnl, pnl_pess=min(pnl, worst) if amb else pnl,
                      r=pnl / (s["risk_pts"] * POINT_VALUE))
