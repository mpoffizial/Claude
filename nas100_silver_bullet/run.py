"""Backtest auf NAS100-Minutenkerzen als Näherung für MNQ (2 USD je Punkt, 1 Kontrakt).

python3 run.py oanda     CSV_DIR   OUT_DIR   (Archiv FutureSharks/financial-data, NAS100_USD)
python3 run.py dukascopy CACHE_DIR OUT_DIR   (mit fetch.py geladen)

VOR DEM ERSTEN ERGEBNIS FESTGELEGT
- Regeln: Rules() unverändert aus dem Pine-Skript v1.0, keine Parametersuche.
- Oanda-Daten 2005-2020: chronologisch 60/40 nach Handelstagen (Entwicklung / Out-of-sample).
- Variante A: Originalkurse. Variante B: jeder Tag mit REF / 09:30-Eröffnung skaliert, damit feste
  Schwellen (Ticks, 80 USD) und Kosten zum heutigen Kursniveau passen. REF ist eine Annahme.
- Kosten: Brutto, Basis, Stress 1, Stress 2. Pessimistisch: mehrdeutige Trades zählen als voller SL.
- Kriterien (OOS): mindestens 100 Fills; Mittel in Stress 1 > 0; Untergrenze 95%-Bootstrap (Basis) > 0;
  ohne die 5 besten Trades positiv. Ein verfehltes Kriterium = Hypothese nicht bestätigt.
"""
import csv, sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import numpy as np
from engine import *

REF = 25000.0
SCEN = {"Brutto": Costs(0, 0, 1), "Basis": Costs(), "Stress 1": Costs(1.25, 4, 2), "Stress 2": Costs(2.0, 8, 4)}
rnd = lambda x: round(x / TICK) * TICK


def grid(raw, scale):
    """raw: Liste (min, o, h, l, c) -> gerundete Spalten, OHLC-konsistent."""
    f = REF / raw[0][1] if scale and raw else 1.0
    out = []
    for m, *p in raw:
        o, h, l, c = (rnd(x * f) for x in p)
        out.append((m, o, max(o, h, l, c), min(o, h, l, c), c))
    return [list(z) for z in zip(*out)] if out else [[]] * 5


def days_oanda(src):
    import pandas as pd
    x = pd.concat([pd.read_csv(f) for f in sorted(Path(src).glob("*/*.csv"))])
    n = pd.to_datetime(x["time"], utc=True).dt.tz_convert("America/New_York")
    x = x.assign(n=n, d=n.dt.date, m=n.dt.hour * 60 + n.dt.minute)
    x = x[(x.m >= 570) & (x.m < 700)].sort_values("n")
    for d, g in x.groupby("d"):
        yield d, list(g[["m", "open", "high", "low", "close"]].itertuples(index=False, name=None))


def days_dukascopy(src):
    from zoneinfo import ZoneInfo
    from fetch import decode
    ny = ZoneInfo("America/New_York")
    for p in sorted(Path(src).glob("*_BID.bi5")):
        d = date.fromisoformat(p.name[:10]); q = p.with_name(f"{d}_ASK.bi5")
        if not q.exists():
            continue
        ask, raw = {x[0]: x for x in decode(q.read_bytes())}, []
        for b in decode(p.read_bytes()):
            a = ask.get(b[0])
            t = (datetime(d.year, d.month, d.day, tzinfo=timezone.utc) + timedelta(seconds=b[0])).astimezone(ny)
            m = t.hour * 60 + t.minute
            if a and b[5] > 0 and t.date() == d and 570 <= m < 700:
                raw.append((m, *((b[i] + a[i]) / 2 for i in (1, 2, 3, 4))))
        yield d, raw


def stats(p):
    p = np.asarray(p, float)
    if len(p) < 2:
        return f"n={len(p)} (zu wenig)"
    win, loss = p[p > 0].sum(), -p[p < 0].sum()
    eq = np.concatenate([[0], p.cumsum()])
    g = np.random.default_rng(42)
    bs = np.concatenate([g.choice(p, (1000, len(p))).mean(1) for _ in range(10)])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return (f"n={len(p)} | Treffer {(p > 0).mean():.1%} | Netto {p.sum():+.2f} | je Trade {p.mean():+.3f} "
            f"[95%-KI {lo:+.3f}, {hi:+.3f}] | PF {win / loss if loss else float('inf'):.2f} | "
            f"MaxDD {(np.maximum.accumulate(eq) - eq).max():.2f} | t={p.mean() / (p.std(ddof=1) / len(p) ** .5):+.2f}")


def main():
    src, path, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    days = list({"oanda": days_oanda, "dukascopy": days_dukascopy}[src](path))
    elig, cal = [], Counter()
    for d, raw in days:
        wd = d.weekday()
        if wd > 4: continue
        if is_holiday(d.year, d.month, d.day, wd): cal["Feiertag"] += 1
        elif is_half_day(d.month, d.day, wd): cal["Halbtag"] += 1
        else: elig.append((d, raw))
    cut = elig[int(len(elig) * .6)][0] if src == "oanda" else date(2024, 1, 1)
    R, L = Rules(), []
    P = L.append
    P(f"Quelle {src} | {elig[0][0]} bis {elig[-1][0]} | {len(elig)} geprüfte Tage | ausgelassen {dict(cal)} | OOS ab {cut}")
    for var, scale in (("A Originalkurse", False), (f"B skaliert auf {REF:.0f}", True)):
        fun, orders, tr = {0: Counter(), 1: Counter()}, {}, []
        for d, raw in elig:
            bars, oos = grid(raw, scale), int(d >= cut)
            reason, s = find_setup(*bars, R)
            fun[oos][reason] += 1
            if s is None: continue
            for sc, k in SCEN.items():
                kind, t = simulate(*bars, s, R, k)
                orders.setdefault((oos, sc), Counter())[kind] += 1
                if t: tr.append(dict(variante=var[0], szenario=sc, datum=d, oos=oos, richtung="LONG" if s["dir"] == 1 else "SHORT",
                                     signal_min=bars[0][s["i"]] + 1, entry=s["entry"], sl=s["sl"], tp=s["tp"], risiko_punkte=s["risk_pts"],
                                     fill_min=bars[0][t["fill_i"]], exit_min=bars[0][t["exit_i"]],
                                     **{x: t[x] for x in ("fill", "exit", "kind", "ambiguous", "pnl", "pnl_pess", "r")}))
        P(f"\n===== Variante {var} (USD je 1 MNQ) =====")
        for oos, nm in ((0, "Entwicklung"), (1, "Out-of-sample")):
            P(f"\n--- {nm}: {sum(fun[oos].values())} Tage ---")
            P("Trichter: " + ", ".join(f"{k} {v}" for k, v in fun[oos].most_common()))
            for sc in SCEN:
                x = [t for t in tr if t["oos"] == oos and t["szenario"] == sc]
                P(f"[{sc}] " + ", ".join(f"{k} {v}" for k, v in orders.get((oos, sc), Counter()).most_common()))
                P("   Emulator       " + stats([t["pnl"] for t in x]))
                P(f"   Pessimistisch  " + stats([t["pnl_pess"] for t in x]) + f" | mehrdeutig {sum(t['ambiguous'] for t in x)}")
                if sc in ("Brutto", "Basis") and x:
                    P(f"   in R           " + stats([t["r"] for t in x]))
                if sc == "Basis" and x:
                    P(f"   Median Risiko {np.median([t['risiko_punkte'] for t in x]):.2f} Punkte")
                    for r in ("LONG", "SHORT"): P(f"   {r:<14} " + stats([t["pnl"] for t in x if t["richtung"] == r]))
                    P("   ohne 5 beste   " + stats(sorted(t["pnl"] for t in x)[:-5]).split(" | MaxDD")[0])
        P("\nBasis je Jahr")
        b = [t for t in tr if t["szenario"] == "Basis"]
        for y in sorted({t["datum"].year for t in b}):
            v = [t["pnl"] for t in b if t["datum"].year == y]
            P(f"  {y}: n={len(v)} Netto {sum(v):+.2f} je Trade {np.mean(v):+.2f} Treffer {np.mean(np.array(v) > 0):.0%}")
        if tr:
            with open(out / f"trades_{var[0]}.csv", "w", newline="") as f:
                w = csv.DictWriter(f, tr[0]); w.writeheader(); w.writerows(tr)
    (out / "ergebnis.txt").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
