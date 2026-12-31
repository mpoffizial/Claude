"""Logiktests an künstlichen Tagen (keine Performance-Aussage)."""
import random
from datetime import date
from engine import *

R, K = Rules(), Costs()


def day(post, after=(100.5, 100.75, 100.25, 100.5)):
    """Range 100..110 aus ruhigen Kerzen, danach vorgegebene Kerzen, dann Auffüllen."""
    bars = [(105, 105.5, 104.5, 105.25)] * 30
    bars[3] = (105, 110, 104.5, 105.25)
    bars[4] = (105, 105.5, 100, 105.25)
    bars += list(post)
    bars += [after] * (125 - len(bars))
    return [570 + i for i in range(len(bars))], *map(list, zip(*bars))


def run(b, k=K):
    reason, s = find_setup(*b, R)
    return (reason, None, None) if s is None else (*simulate(*b, s, R, k), s)


SWEEP = [(100.5, 101, 98, 100.5),        # Durchbruch und Rückschluss in einer Kerze; zugleich C1
         (100.5, 104, 100.25, 103.75),   # C2
         (103.75, 104.5, 103, 104)]      # C3: Lücke 101..103, Entry 102, SL 97.5, TP 111

def test_tp():
    k, t, s = run(day(SWEEP + [(104, 104, 101.75, 103), (103, 109, 103, 109), (109, 111.25, 108, 111)]))
    assert (s["entry"], s["sl"], s["tp"]) == (102, 97.5, 111) and k == "TP"
    assert t["pnl"] == 9 * 2 - 1.5 and not t["ambiguous"]

def test_touch_is_no_fill():
    k, t, _ = run(day(SWEEP + [(104, 104, 102, 103)] * 12, (103, 103.5, 102, 103)))
    assert k == "Storno: verfallen" and t is None

def test_sl_same_bar():
    k, t, _ = run(day(SWEEP + [(104, 104, 97, 98)]))
    assert k == "SL" and t["pnl"] == (97.0 - 102) * 2 - 1.5

def test_tp_on_fill_bar_not_credited():
    k, t, _ = run(day(SWEEP + [(104, 112, 101, 105), (105, 105, 97, 97)]))
    assert k == "SL" and t["ambiguous"]

def test_target_before_fill():
    # Die Gegenseite (110.25) liegt unter dem TP (111); beide Male wird storniert.
    assert run(day(SWEEP + [(104, 111, 103, 110)]))[0] == "Storno: Ziel vor Fill"
    assert run(day(SWEEP + [(104, 110.25, 103, 110)]))[0] == "Storno: Gegenseite vor Fill"

def test_time_exit():
    k, t, _ = run(day(SWEEP + [(104, 104, 101, 103)], (103, 103.5, 102, 103)))
    assert k == "ZEIT" and 570 + t["exit_i"] == 689 and t["pnl"] == (102.5 - 102) * 2 - 1.5

def test_gap_through_stop():
    k, t, _ = run(day(SWEEP + [(104, 104, 101, 103), (90, 91, 89, 90)]))
    assert k == "SL" and t["exit"] == 89.5

def test_no_sweep_variants():
    assert run(day([(100.5, 101, 100, 100.5)] * 95))[0] == "Kein Durchbruch bis 11:00"
    assert run(day([(100.5, 110.25, 99.75, 100.5)]))[0] == "Beide Seiten in einer Kerze"
    assert run(day([(100, 100, 98, 99)] * 6))[0] == "Ausbruch ohne Rückschluss"
    assert run(day(SWEEP[:1] + [(100.5, 101, 97.75, 100.5)]))[0] == "Neues Extrem nach Sweep"
    assert run(day(SWEEP[:1] + [(100.5, 110.25, 100, 100.5)]))[0] == "Gegenseite vor Signal"

def test_risk_cap():
    p = [(100.5, 101, 60, 100.5)] + SWEEP[1:]
    assert run(day(p))[0] == "Verworfen: Risiko zu hoch"

def rand_day(rng):
    x, bars = 20000.0, []
    for _ in range(125):
        p = [x]
        for _ in range(12):
            p.append(p[-1] + rng.choice((-1, 1)) * rng.choice((0, 1, 2, 4, 10)) * TICK)
        bars.append((p[0], max(p), min(p), p[-1]))
        x = p[-1] + rng.choice((-1, 0, 1)) * TICK
    return [570 + i for i in range(125)], *map(list, zip(*bars))

def test_mirror_and_no_lookahead():
    rng, orders, fills = random.Random(1), 0, 0
    for _ in range(4000):
        m, o, h, l, c = b = rand_day(rng)
        neg = lambda a: [40000 - x for x in a]
        k1, t1, s1 = run(b)
        k2, t2, s2 = run((m, neg(o), neg(l), neg(h), neg(c)))
        assert k1 == k2 and (t1 is None) == (t2 is None)
        if t1:
            fills += 1
            assert abs(t1["pnl"] - t2["pnl"]) < 1e-9 and t1["fill_i"] > s1["i"]
            assert t1["exit_i"] <= 119
        if s1:
            orders += 1
            n = s1["i"] + 1          # Signal muss ohne jede spätere Kerze identisch sein
            assert find_setup(m[:n], o[:n], h[:n], l[:n], c[:n], R)[1] == s1
    assert orders > 100 and fills > 50
    print("Zufallstage: Orders", orders, "Fills", fills)

def test_calendar():
    for y, m, d in [(2023,1,2),(2024,1,15),(2024,2,19),(2024,5,27),(2024,6,19),(2026,7,3),(2024,9,2),(2024,11,28),(2022,12,26),(2021,12,24)]:
        assert is_holiday(y, m, d, date(y, m, d).weekday()), (y, m, d)
    for y, m, d in [(2024,11,29),(2024,7,3),(2025,12,24)]:
        assert is_half_day(m, d, date(y, m, d).weekday())
    assert not is_holiday(2021, 12, 31, 4) and not is_holiday(2021, 6, 18, 4)

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok", n)
