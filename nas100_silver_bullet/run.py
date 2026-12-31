"""Backtest auf NAS100-CFD-Minutenkerzen als Näherung für MNQ. Aufruf: python3 run.py CACHE_DIR OUT_DIR"""
import csv, random, sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, median, stdev
from zoneinfo import ZoneInfo
from engine import *
from fetch import decode

NY = ZoneInfo("America/New_York")
PERIODS = {"Entwicklung 2019-05..2023": (date(2019, 5, 6), date(2023, 12, 31)),
           "Out-of-sample 2024..2026": (date(2024, 1, 1), date(2026, 12, 31))}
SCEN = {"Basis": Costs(), "Stress 1": Costs(1.25, 4, 2), "Stress 2": Costs(2.0, 8, 4)}
rnd = lambda x: round(x / TICK) * TICK


def load(cache, d):
    """Mitte aus Bid/Ask, auf 0,25 gerundet, 09:30-11:39 NY, nur Minuten mit Umsatz."""
    b, a = (decode((cache / f"{d}_{s}.bi5").read_bytes()) for s in ("BID", "ASK"))
    a = {x[0]: x for x in a}
    out, spr = [], []
    base = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
    for x in b:
        y = a.get(x[0])
        if y is None or x[5] <= 0:
            continue
        t = (base + timedelta(seconds=x[0])).astimezone(NY)
        m = t.hour * 60 + t.minute
        if t.date() == d and 570 <= m < 700:
            o, h, l, c = (rnd((x[i] + y[i]) / 2) for i in (1, 2, 3, 4))
            out.append((m, o, max(o, h, l, c), min(o, h, l, c), c))
            spr.append(y[4] - x[4])
    return ([list(z) for z in zip(*out)] if out else [[]] * 5), spr


def stats(tr, key="pnl"):
    p = [t[key] for t in tr]
    if len(p) < 2:
        return f"n={len(p)} (zu wenig)"
    win, loss = sum(x for x in p if x > 0), -sum(x for x in p if x < 0)
    eq = peak = dd = 0
    for x in p:
        eq += x; peak = max(peak, eq); dd = max(dd, peak - eq)
    g = random.Random(42)
    bs = sorted(mean(g.choices(p, k=len(p))) for _ in range(10000))
    return (f"n={len(p)} | Treffer {sum(x > 0 for x in p) / len(p):.1%} | Netto {sum(p):+.2f} USD | "
            f"je Trade {mean(p):+.2f} USD [95%-KI {bs[250]:+.2f}, {bs[9749]:+.2f}] | PF {win / loss if loss else float('inf'):.2f} | "
            f"MaxDD {dd:.2f} USD | t={mean(p) / (stdev(p) / len(p) ** .5):+.2f}")


def main():
    cache, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(exist_ok=True)
    R, rows, spreads, lines = Rules(), {k: [] for k in SCEN}, {}, []
    funnel = {p: Counter() for p in PERIODS}
    outcome = {(p, s): Counter() for p in PERIODS for s in SCEN}
    for pname, (a, b) in PERIODS.items():
        for n in range((b - a).days + 1):
            d = a + timedelta(n); wd = d.weekday()
            if wd > 4: continue
            if is_holiday(d.year, d.month, d.day, wd): funnel[pname]["Feiertag"] += 1; continue
            if is_half_day(d.month, d.day, wd): funnel[pname]["Halbtag"] += 1; continue
            if not (cache / f"{d}_BID.bi5").exists() or not (cache / f"{d}_ASK.bi5").exists():
                funnel[pname]["Datei fehlt"] += 1; continue
            bars, spr = load(cache, d)
            if spr: spreads.setdefault(d.year, []).append(median(spr))
            reason, s = find_setup(*bars, R)
            funnel[pname][reason] += 1
            if s is None: continue
            for sc, k in SCEN.items():
                kind, t = simulate(*bars, s, R, k)
                outcome[pname, sc][kind] += 1
                if t: rows[sc].append(dict(date=d, period=pname, dir="LONG" if s["dir"] == 1 else "SHORT",
                        signal=bars[0][s["i"]] + 1, entry=s["entry"], sl=s["sl"], tp=s["tp"], risk_pts=s["risk_pts"],
                        fill_min=bars[0][t["fill_i"]], exit_min=bars[0][t["exit_i"]],
                        **{x: t[x] for x in ("fill", "exit", "kind", "ambiguous", "pnl", "pnl_pess", "r")}))
    P = lines.append
    for pname in PERIODS:
        P(f"\n## {pname}"); P("Tage: " + ", ".join(f"{k} {v}" for k, v in funnel[pname].most_common()))
        for sc in SCEN:
            tr = [t for t in rows[sc] if t["period"] == pname]
            P(f"\n### {sc}"); P("Orderverlauf: " + ", ".join(f"{k} {v}" for k, v in outcome[pname, sc].most_common()))
            P("Emulator:      " + stats(tr)); P("Pessimistisch: " + stats(tr, "pnl_pess") + f" | mehrdeutig {sum(t['ambiguous'] for t in tr)}")
            if sc == "Basis" and tr:
                P(f"Mittel in R: {mean(t['r'] for t in tr):+.3f} | Median Risiko {median(t['risk_pts'] for t in tr):.2f} Punkte")
                for x in ("LONG", "SHORT"): P(f"  {x}: " + stats([t for t in tr if t["dir"] == x]))
                P("  ohne 5 beste: " + stats(sorted(tr, key=lambda t: t["pnl"])[:-5]).split(" | MaxDD")[0])
    P("\n## Basis je Jahr")
    for y in sorted({t["date"].year for t in rows["Basis"]}):
        P(f"{y}: " + stats([t for t in rows["Basis"] if t["date"].year == y]))
    P("\nMedian CFD-Spread (Punkte) je Jahr: " + ", ".join(f"{y}: {median(v):.2f}" for y, v in sorted(spreads.items())))
    oos = lambda sc: [t for t in rows[sc] if t["period"].startswith("Out")]
    (out / "ergebnis.txt").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
    for sc, tr in rows.items():
        if tr:
            with open(out / f"trades_{sc.lower().replace(' ', '')}.csv", "w", newline="") as f:
                w = csv.DictWriter(f, tr[0]); w.writeheader(); w.writerows(tr)
    print("\nOOS-Fills Basis:", len(oos("Basis")))


if __name__ == "__main__":
    main()
