# NAS100-Backtest der Silver-Bullet-Regeln

Python-Nachbau des Pine-Skripts v1.0 mit eingefrorenen Regeln. **Noch kein Ergebnis:** Es fehlen Kursdaten.
Daten: NAS100-CFD `USATECHIDXUSD` von Dukascopy (Mitte aus Bid/Ask, auf 0,25 gerundet) als Näherung für MNQ.

| Datei | Zweck |
|---|---|
| `engine.py` | Regeln, Feiertage und Nachbau des TradingView-Fill-Modells |
| `test_engine.py` | Logiktests an künstlichen Tagen |
| `fetch.py` | Datendownload mit Pausen, setzt nach Abbruch fort |
| `run.py` | Entwicklung, Out-of-sample, Kosten-Stress, Jahre, Trade-Listen |

```
pip install tzdata          # nur unter Windows nötig
python3 test_engine.py
python3 fetch.py backtest_data 2019-05-06 2026-12-30
python3 run.py backtest_data ergebnis
```

Der Dukascopy-Server begrenzt Anfragen (HTTP 429). Offizielle Alternative ist ein S3-Bucket,
bei dem der Abrufer die AWS-Kosten trägt: https://wiki.dukascopy.com/en/development/data-export
