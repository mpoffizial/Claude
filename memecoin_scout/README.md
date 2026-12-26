# Memecoin Scout

Findet sehr junge Meme-Coins auf Solana, die gerade echte Nachfrage bekommen, prüft sie auf
Betrug und meldet die besten im Terminal und auf Wunsch per Telegram aufs Handy.

Der Bot **sucht und meldet nur**. Er kauft nichts und braucht weder Wallet noch Geld.

> **Bitte vorher lesen:** Niemand kann garantieren, einen Coin vor allen anderen zu finden.
> Die meisten Meme-Coins fallen auf fast null, auch viele, die der Bot meldet. Eine Meldung ist
> ein Hinweis zum Anschauen, kein Kaufsignal. Setze nur Geld ein, das du komplett verlieren kannst.

## Schnellstart

1. [Python](https://www.python.org/downloads/) 3.10 oder neuer installieren
   (unter Windows beim Installieren „Add Python to PATH“ ankreuzen).
2. Terminal im Projektordner öffnen (dort, wo auch der Ordner `memecoin_scout` liegt):

```bash
pip install -r memecoin_scout/requirements.txt
python -m memecoin_scout
```

Unter Mac und Linux heißen die Befehle meist `pip3` und `python3`. Beenden mit Strg+C.
Kosten und API-Schlüssel gibt es keine, alle Datenquellen sind frei zugänglich.

**Meldungen aufs Handy:** `python -m memecoin_scout telegram` führt dich Schritt für Schritt durch.

### Alle Befehle

| Befehl | Was er tut |
|---|---|
| `python -m memecoin_scout` | Bot starten |
| `python -m memecoin_scout report` | Wie gut waren die Meldungen wirklich? |
| `python -m memecoin_scout check ADRESSE` | Einen einzelnen Coin prüfen |
| `python -m memecoin_scout trends` | Was geht gerade viral? |
| `python -m memecoin_scout winners` | Wie haben große Coins angefangen? (dauert 10 bis 20 Minuten) |

Der Bot muss laufen, um etwas zu finden, am besten Tag und Nacht (ein alter Laptop oder ein
kleiner Server reicht). In der ersten Stunde lernt er, welche Themen normal sind.

## Die Strategie

Zehntausende Coins entstehen jeden Tag. Kein Mensch kann sie alle ansehen, ein Programm schon.
Der Bot sucht nach vier Dingen, die große Gewinner gemeinsam hatten:

**1. Das Thema geht gerade viral.** Tausende Leute beobachten TikTok, X und die Nachrichten, um
als Erste den passenden Coin zu starten. Diese Launches sind deshalb selbst der schnellste
Trend-Sensor: Starten plötzlich viele *verschiedene* Leute Coins zum selben Thema, passiert
gerade etwas. Der Bot vergleicht jedes Thema mit seiner normalen Häufigkeit und meldet
Ausreißer als „Themenwelle“. Google Trends, Bluesky und KnowYourMeme kommen als zweite Quelle dazu.

**2. Es ist der führende Coin des Themas.** Zu jedem Trend entstehen Dutzende Kopien. Punkte
bekommt vor allem der Coin, auf den der größte Teil des Handels entfällt.

**3. Viele echte Käufer statt weniger großer.** Gezählt werden verschiedene Wallets, nicht
Transaktionen, denn die lassen sich leicht fälschen.

**4. Er ist sauber verteilt.** Halten wenige Wallets das meiste, verkaufen sie auf die Käufer ab.

Zwei Arten von Meldungen:

- **FRÜH:** ein neuer Coin mit ungewöhnlich breiter Nachfrage.
- **ERWACHT:** ein Coin, der schon Tage oder Wochen existiert und dessen Thema *jetzt* viral geht.
  Viele der größten Gewinner explodierten nicht am ersten Tag.

### Betrugsfilter

Ein einziger Treffer reicht, und der Coin wird nie gemeldet: Ersteller kann Coins nachdrucken oder
Wallets einfrieren, Verkaufssteuer oder Verkaufssperre, Top 10 halten über 45 %, eine Wallet über
15 %, Liquidität abziehbar, Coin in unter zwei Minuten „an die Börse gekauft“ und weitere.

### Der Bot lernt mit

Jeder geprüfte Coin wird gespeichert, auch die nicht gemeldeten, und 24 Stunden später
nachgemessen. Daraus entstehen drei Dinge:

- **Was Gewinner gemeinsam hatten:** Für jedes Merkmal zeigt `report`, wie viel häufiger Coins
  damit mindestens 5x gemacht haben.
- **Ein Lernmodell:** Es wird nur an Coins getestet, die es nie gesehen hat, und fließt erst dann
  in die Punktzahl ein, wenn es dort klar besser ist als das feste Punktesystem.
- **Gewinner-Wallets und Gewinner-Themen:** Wer früh große Anteile an mehreren Gewinnern hielt und
  welche Themen zuletzt liefen.

Dafür braucht er mindestens 400 geprüfte Coins mit 30 Gewinnern. **Die Startgewichte sind aus
Studien abgeleitete Annahmen und noch nicht bewiesen.** Ob der Bot wirklich besser ist als Zufall,
sagt dir `report` nach etwa 30 ausgewerteten Meldungen, auch wenn die Antwort Nein lautet.

## Worauf die Strategie beruht

Die Quellen wurden über Suchergebnisse ausgewertet und nicht alle im Original gelesen.

| Befund | Folge für den Bot |
|---|---|
| Je nach Studie schaffen es nur 0,2 bis 2,5 % der Pump.fun-Coins an die Börse ([1](https://arxiv.org/abs/2602.14860), [2](https://arxiv.org/html/2607.02823v3), [3](https://cabal-hunter.com/blog/pumpfun-graduation-is-not-safety)) | Fast alles wird früh aussortiert |
| 82 % dieser Coins sind danach trotzdem unter 5.000 $ wert ([3](https://cabal-hunter.com/blog/pumpfun-graduation-is-not-safety)) | „An der Börse“ zählt nicht als Erfolg, gemessen wird der Kurs |
| Im Schnitt halten abgesprochene Wallets 36,5 % eines Coins ([4](https://arxiv.org/abs/2602.13480)) | Verteilung und Insider zählen stark |
| 42 % von 138 untersuchten Börsengängen dauerten höchstens zwei Blöcke, meist Selbstkäufe ([5](https://memefees.com/research/pump-fun-graduations-2026)) | Zu schnelle Börsengänge fallen durch |
| Coins mit Telegram-Gruppe schafften es etwa fünfmal so oft an die Börse ([2](https://arxiv.org/html/2607.02823v3)) | Punkte für echte Kanäle |
| Der typische Meme-Coin erreicht sein Hoch erst rund 17 Tage nach dem Start ([6](https://coincentral.com/memecoin-statistics-2026-market-cap-returns-lifespan-data-and-why-97-fail)) | Auch ältere Coins werden beobachtet |
| Moo Deng, Peanut und Penguin brauchten 8 bis 17 Tage bis zur Explosion ([7](https://www.chaincatcher.com/en/article/2159116), [8](https://coinmarketcap.com/academy/article/meme-coin-news-meme-coin-volumes-hit-2026-high-as-penguin-meme-sparks-breakout-and-more)) | Meldungsart „ERWACHT“ |
| Erfolgreichen Wallets nachzukaufen bringt für sich allein wenig ([9](https://arxiv.org/pdf/2610.39458), [10](https://arxiv.org/pdf/2601.08641)) | Gewinner-Wallets geben nur wenige Punkte |

## Grenzen

- Nur Solana, weil dort fast alle neuen Meme-Coins entstehen.
- Profi-Bots kaufen in Sekunden. Dieser Bot braucht ein paar Minuten, um Betrug auszusortieren.
- TikTok, X und Reddit lassen sich nicht frei abfragen. Trends von dort sieht der Bot erst,
  wenn sie bei Coin-Startern, Google, Bluesky oder KnowYourMeme ankommen.
- Alle Quellen sind kostenlos und können sich ändern oder ausfallen. Der Bot läuft dann mit den
  übrigen weiter und zeigt die Störung an.
- Der Betrugsfilter erkennt vieles, aber nicht alles.

## Einstellungen

Alle Grenzwerte stehen mit Erklärung in `config.py`, zum Beispiel:

| Einstellung | Bedeutung | Standard |
|---|---|---|
| `AlertConfig.min_score` | Mindestpunktzahl für eine Meldung | 60 |
| `AlertConfig.max_per_day` | Ungefähre Meldungen pro Tag, die Schwelle steigt automatisch | 12 |
| `CandidateConfig.min_mcap_usd` | Kleinster Marktwert, der geprüft wird | 8.000 $ |
| `CandidateConfig.max_mcap_usd` | Darüber gilt ein Coin nicht mehr als früh | 3 Mio. $ |

Daten und Log liegen im Ordner `memecoin_data`. Wer ihn löscht, löscht auch alles Gelernte.

## Aufbau

```
memecoin_scout/
  main.py          Befehle
  scout.py         Ablauf: finden, filtern, prüfen, melden, nachmessen
  config.py        alle Einstellungen
  storage.py       Datenbank (SQLite)
  data/            Datenquellen (PumpPortal, Pump.fun, DexScreener, GeckoTerminal, RugCheck, Trends)
  strategy/        Themenwellen, Betrugsfilter, Punkte, Erfolgsmessung, Lernen
  monitoring/      Meldungen, Anzeige, Auswertung
  tests/           Tests, darunter ein kompletter Durchlauf gegen einen simulierten Markt
```

Tests ausführen: `pip install pytest`, dann `python -m pytest memecoin_scout`.
