"""Lädt 1-Minuten-Kerzen USATECHIDXUSD (NAS100-CFD, Dukascopy), Bid und Ask, je Handelstag.

Aufruf: python3 fetch.py CACHE_DIR START ENDE   (Daten JJJJ-MM-TT, Ende inklusive)
"""
import lzma, struct, sys, time, urllib.error, urllib.request
from datetime import date, timedelta
from pathlib import Path
from engine import is_holiday

URL = "https://datafeed.dukascopy.com/datafeed/USATECHIDXUSD/{y}/{m0:02d}/{d:02d}/{side}_candles_min_1.bi5"
SCALE = 1000.0
PAUSE = 1.5     # Sekunden zwischen Anfragen; der Server begrenzt die Rate


def decode(raw):
    """Liste (Sekunde seit 00:00 UTC, o, h, l, c, volumen). Dateireihenfolge ist o, c, l, h."""
    if not raw:
        return []
    return [(t, o / SCALE, h / SCALE, l / SCALE, c / SCALE, v)
            for t, o, c, l, h, v in struct.iter_unpack(">5if", lzma.decompress(raw))]


def get(cache, d, side):
    p = cache / f"{d}_{side}.bi5"
    if p.exists():
        return "cache"
    url = URL.format(y=d.year, m0=d.month - 1, d=d.day, side=side)
    for n in range(8):
        try:
            with urllib.request.urlopen(url, timeout=40) as r:
                raw = r.read()
            tmp = p.with_suffix(".tmp"); tmp.write_bytes(raw); tmp.rename(p)
            time.sleep(PAUSE)
            return "ok"
        except urllib.error.HTTPError as e:
            if e.code == 404:
                p.write_bytes(b"")
                return "404"
            err = str(e)
        except Exception as e:
            err = repr(e)
        time.sleep(min(60, PAUSE * 2 ** (n + 1)))      # bei 429 deutlich langsamer werden
    return f"FEHLER {d} {side}: {err}"


def main():
    cache = Path(sys.argv[1]); cache.mkdir(parents=True, exist_ok=True)
    a, b = map(date.fromisoformat, sys.argv[2:4])
    days = [a + timedelta(i) for i in range((b - a).days + 1)]
    days = [d for d in days if d.weekday() < 5 and not is_holiday(d.year, d.month, d.day, d.weekday())]
    res = []
    for d in days:
        for side in ("BID", "ASK"):
            res.append(get(cache, d, side))
            if len(res) % 100 == 0:
                print(d, len(res), "von", 2 * len(days), flush=True)
    fails = [r for r in res if r.startswith("FEHLER")]
    print(len(days), "Tage |", {k: res.count(k) for k in ("ok", "cache", "404")}, "| Fehler", len(fails))
    print("\n".join(fails[:10]))


if __name__ == "__main__":
    main()
