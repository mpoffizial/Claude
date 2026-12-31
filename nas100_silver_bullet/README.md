# NAS100-Backtest der Silver-Bullet-Regeln

Python-Nachbau des Pine-Skripts v1.0 mit eingefrorenen Regeln, 1 MNQ zu 2 USD je Punkt.

**Ergebnis: Hypothese nicht bestätigt.** Oanda-CFD-Daten 03.01.2005 bis 13.05.2020, 3.835 geprüfte Tage,
Out-of-sample ab 21.03.2014. Die Kriterien standen vor dem ersten Lauf fest (siehe `run.py`).

| Out-of-sample, Basiskosten | Fills | Treffer | Netto | je Trade | Profitfaktor |
|---|---|---|---|---|---|
| A Originalkurse | 141 | 40,4 % | -78,50 USD | -0,56 USD | 0,96 |
| B auf 25.000 Punkte skaliert | 117 | 33,3 % | -741,50 USD | -6,34 USD | 0,81 |

Grenzen: CFD statt MNQ-Future, keine Daten nach Mai 2020, OHLC-Fill-Modell, Skalierung in B ist eine Annahme.
Vollständige Zahlen: `ergebnis_oanda/ergebnis.txt`, einzelne Trades: `ergebnis_oanda/trades_A.csv` und `trades_B.csv`.

| Datei | Zweck |
|---|---|
| `engine.py` | Regeln, Feiertage und Nachbau des TradingView-Fill-Modells |
| `test_engine.py` | Logiktests an künstlichen Tagen |
| `fetch.py` | Datendownload mit Pausen, setzt nach Abbruch fort |
| `run.py` | Entwicklung, Out-of-sample, Kosten-Stress, Jahre, Trade-Listen |

```
pip install pandas numpy tzdata
python3 test_engine.py
# Quelle: https://github.com/FutureSharks/financial-data
python3 run.py oanda <archiv>/pyfinancialdata/data/currencies/oanda/NAS100_USD ergebnis_oanda
# Neuere Daten (Dukascopy, Server drosselt mit HTTP 429; setzt nach Abbruch fort)
python3 fetch.py ../backtest_data 2019-05-06 2026-12-30
python3 run.py dukascopy ../backtest_data ergebnis_dukascopy
```
