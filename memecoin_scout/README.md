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
2. Projekt herunterladen: auf der GitHub-Seite **Code → Download ZIP**, dann entpacken.
3. Terminal im entpackten Ordner öffnen (dort, wo auch der Ordner `memecoin_scout` liegt; unter
   Windows: `cmd` in die Adresszeile des Ordners tippen und Enter drücken) und eingeben:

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
| `python -m memecoin_scout winners` | Wie haben große Coins angefangen? (dauert 10 bis 30 Minuten) |

Der Bot muss laufen, um etwas zu finden, am besten Tag und Nacht (ein alter Laptop oder ein
kleiner Server reicht). In der ersten Stunde lernt er, welche Themen normal sind. Er lädt etwa
1 bis 2 GB am Tag herunter, also besser nicht über mobiles Internet laufen lassen.

## Die Strategie

Zehntausende Coins entstehen jeden Tag. Kein Mensch kann sie alle ansehen, ein Programm schon.

**Schneller als die großen Seiten.** Neue Coins erscheinen erst 45 bis 60 Sekunden nach dem Start
auf DexScreener, und die Kurse dort sind im Mittel 30 Sekunden alt (selbst gemessen). Der Bot
erfährt von neuen Coins direkt beim Start und liest ihre Kurse live aus der Blockchain.

Unter allen neuen Coins sucht er nach vier Dingen, die bei Gewinnern auffielen:

**1. Eine echte Menschenmenge.** Dafür gibt es die meisten Punkte: viele verschiedene Käufer pro
Minute, die jeweils nur kleine Beträge einsetzen, statt weniger Großkäufer und Bots. Gezählt
werden Wallets, nicht Transaktionen, denn die lassen sich leicht fälschen.

**2. Das Thema geht gerade viral.** Tausende Leute beobachten TikTok, X und die Nachrichten, um
als Erste den passenden Coin zu starten. Diese Launches sind deshalb selbst der schnellste
Trend-Sensor: Starten plötzlich viele *verschiedene* Leute Coins zum selben Thema, passiert
gerade etwas. Der Bot vergleicht jedes Thema mit seiner normalen Häufigkeit und meldet
Ausreißer als „Themenwelle“. Google Trends, Bluesky und KnowYourMeme kommen als zweite Quelle dazu.

**3. Es ist der führende Coin des Themas.** Zu jedem Trend entstehen Dutzende Kopien. Punkte
bekommt vor allem der Coin, auf den der größte Teil des Handels entfällt.

**4. Er ist noch klein und sauber verteilt.** Die meisten Coins erreichen ihr Hoch wenige Minuten,
nachdem die Menge kommt. Und halten wenige Wallets das meiste, verkaufen sie auf die Käufer ab.

Drei Arten von Meldungen:

- **FRÜH:** ein neuer Coin mit ungewöhnlich breiter Nachfrage, meist ein bis drei Minuten nach dem
  Start. Das ist die früheste, aber auch die riskanteste Meldung. Vorher schaut der Bot noch
  25 Sekunden zu, ob der Kurs hält, denn manche Coins stürzen genau dann ab.
- **HEBT AB:** ein Coin, der mindestens auf das 2,5-Fache gestiegen ist, seit er den Betrugsfilter
  bestanden hat. Die meisten Blender sind bis dahin schon abgestürzt. Oft ist der Coin dann immer
  noch weniger als 100.000 $ wert.
- **ERWACHT:** ein Coin, der schon Tage oder Wochen existiert und plötzlich wieder gefragt ist, zum
  Beispiel weil sein Thema *jetzt* viral geht. Viele der größten Gewinner explodierten nicht am
  ersten Tag.

FRÜH kommt nur bei den Besten: In den ersten Stunden braucht ein Coin mindestens 55 Punkte. Danach
vergleicht der Bot ihn mit allen Coins der letzten 24 Stunden und meldet nur etwa die 24 besten am
Tag. Mit jeder Meldung steigt die Hürde für die nächste Stunde ein wenig. HEBT AB kommt höchstens
dreimal pro Stunde. Für ERWACHT reicht eins von beiden: genug Punkte oder derselbe starke Anstieg.

Gemeldete Coins beobachtet der Bot eine Woche lang weiter, in der ersten Stunde sogar alle fünf
Sekunden. Er schreibt dir bei 2x, 5x, 10x und so weiter und warnt, sobald der Kurs 30 % unter
seinem Höchststand liegt oder die Liquidität abgezogen wird. Nach einem neuen Hoch warnt er wieder.

### Betrugsfilter

Ein einziger Treffer reicht, und der Coin wird nicht gemeldet:

- **Fallen im Coin selbst:** Ersteller kann Coins nachdrucken oder Wallets einfrieren, Steuer oder
  Sperre beim Verkaufen, Liquidität kann abgezogen werden
- **Zu viel in wenigen Händen:** Top 10 halten über 45 %, eine Wallet über 15 %, verbundene
  Insider-Wallets über 30 %
- **Vorgetäuschte Käufer:** viele große Halter mit exakt gleichem Guthaben (eine Person mit vielen
  Wallets), viele Käufer, aber kaum Verkäufer, ständiges Hin- und Herhandeln, die meisten Käufer
  haben sofort wieder verkauft, verschenkte Coins statt echter Käufe
- **Selbst an die Börse gekauft:** Coin war in unter einer Minute ausverkauft

Auch Themenwellen werden gefälscht: Im Live-Test startete jemand denselben Coin 29-mal mit 29
verschiedenen Wallets. Solche Serien zählt der Bot als eine Person.

### Der Bot lernt mit

Jeder geprüfte Coin wird gespeichert, auch die nicht gemeldeten, und 24 Stunden später
nachgemessen. Daraus entstehen drei Dinge:

- **Was Gewinner gemeinsam hatten:** Für jedes Merkmal zeigt `report`, wie viel häufiger Coins
  damit mindestens 5x gemacht haben.
- **Ein Lernmodell:** Es wird nur an Coins getestet, die es nie gesehen hat, und fließt erst dann
  in die Punktzahl ein, wenn es dort klar besser ist als das feste Punktesystem.
- **Gewinner-Wallets und Gewinner-Themen:** Wer früh große Anteile an mehreren Gewinnern hielt und
  welche Themen zuletzt liefen.

Dafür braucht er mindestens 400 geprüfte Coins mit 30 Gewinnern, also einige Tage Dauerbetrieb.
**Die Startgewichte stammen aus Studien und einem kurzen Live-Test und sind nicht bewiesen** (siehe
unten). Ob der Bot wirklich besser ist als Zufall, sagt dir `report` für jede Meldungsart, sobald
30 Meldungen davon ausgewertet sind, auch wenn die Antwort Nein lautet.

## Was der Live-Test gezeigt hat

Am 26.12.2026 lief der Bot rund viereinhalb Stunden am echten Markt. Das ist eine kleine Stichprobe
und kein Beweis. Mit der ersten Hälfte wurden die Punkte eingestellt, die zweite Hälfte war die Probe.

**Was sich bestätigt hat**

- **Der Betrugsfilter wirkt.** Von den gesperrten jungen Coins verlor gut die Hälfte binnen
  20 Minuten mindestens 90 % (92 von 171), von den übrigen nur 8 von 116.
- **Es gibt die großen Sprünge.** Von den 116 jungen Coins, die den Filter bestanden, verdoppelten
  sich 20 binnen 20 Minuten. Fünf stiegen später auf das 14- bis 17-Fache.
- **Die meisten fallen trotzdem.** 81 der 116 hatten nach 20 Minuten mindestens die Hälfte verloren.
- **Abstürze kommen in Sekunden.** Ein gemeldeter Coin verlor 62 % in 8 Sekunden. Die Warnung bei
  30 % kommt dann zu spät.

**Was sich nicht bestätigt hat**

- **Die Punkte.** In der ersten Hälfte verdoppelten sich 9 von 17 Coins mit mindestens 45 Punkten,
  darunter nur 2 von 29. In der zweiten Hälfte waren es 7 von 42 gegen 2 von 28. Das kann Zufall sein.
- **FRÜH als Kaufsignal.** Von 16 Meldungen erreichten danach nur 3 das Doppelte, und 11 standen am
  Ende mindestens 80 % im Minus. Vier fielen sofort. Deshalb wartet der Bot jetzt die 25 Sekunden.

**Was noch offen ist**

- **HEBT AB.** In den Daten, aus denen die Regel stammt, verdoppelten sich danach 7 von 11 Coins, in
  den neuen Daten 3 von 7. Wer bei den neuen immer eine Minute später gekauft und 30 % unter dem
  Hoch verkauft hätte, hätte im Schnitt 4 % verloren. Ein gemeldeter Coin verlor nach fünf Minuten
  99 %. Die Lücke, durch die er rutschte, ist geschlossen, aber es wird andere geben.
- **ERWACHT.** Kam im Live-Test nicht vor und ist nur am simulierten Markt geprüft.

**Rückblick auf große Coins.** `winners` hat 18 Coins untersucht, die über 1 Mio. $ wert wurden. Der
typische war eine Stunde nach dem Börsengang rund 57.000 $ wert, brauchte 19 Stunden bis 1 Mio. $ und
erreichte sein Hoch nach 17 Tagen. Sechs waren nach einem Tag noch keine 120.000 $ wert. Man muss
also nicht in der ersten Minute dabei sein. Darauf beruhen HEBT AB und ERWACHT.

## Worauf die Strategie beruht

Die Quellen wurden über Suchergebnisse ausgewertet und nicht alle im Original gelesen.

| Befund | Folge für den Bot |
|---|---|
| Je nach Studie schaffen es nur 0,2 bis 2,5 % der Pump.fun-Coins an die Börse ([1](https://arxiv.org/abs/2602.14860), [2](https://arxiv.org/html/2607.02823v3), [3](https://cabal-hunter.com/blog/pumpfun-graduation-is-not-safety)) | Fast alles wird früh aussortiert |
| 82 % dieser Coins sind danach trotzdem unter 5.000 $ wert ([3](https://cabal-hunter.com/blog/pumpfun-graduation-is-not-safety)) | „An der Börse“ zählt nicht als Erfolg, gemessen wird der Kurs |
| Im Schnitt halten abgesprochene Wallets 36,5 % eines Coins ([4](https://arxiv.org/abs/2602.13480)) | Liegt zu viel in wenigen Händen, fällt der Coin durch |
| 42 % von 138 untersuchten Börsengängen dauerten höchstens zwei Blöcke, meist Selbstkäufe ([5](https://memefees.com/research/pump-fun-graduations-2026)) | Zu schnelle Börsengänge fallen durch |
| Coins mit Telegram-Gruppe schafften es etwa fünfmal so oft an die Börse ([2](https://arxiv.org/html/2607.02823v3)) | Nur noch 1 Punkt, weil heute kaum ein neuer Coin eine hat |
| Der typische Meme-Coin erreicht sein Hoch erst rund 17 Tage nach dem Start ([6](https://coincentral.com/memecoin-statistics-2026-market-cap-returns-lifespan-data-and-why-97-fail)) | Auch ältere Coins werden beobachtet |
| Moo Deng, Peanut und Penguin brauchten 8 bis 17 Tage bis zur Explosion ([7](https://www.chaincatcher.com/en/article/2159116), [8](https://coinmarketcap.com/academy/article/meme-coin-news-meme-coin-volumes-hit-2026-high-as-penguin-meme-sparks-breakout-and-more)) | Meldungsart „ERWACHT“ |
| Erfolgreichen Wallets nachzukaufen bringt für sich allein wenig ([9](https://arxiv.org/pdf/2610.39458), [10](https://arxiv.org/pdf/2601.08641)) | Gewinner-Wallets geben nur wenige Punkte |

## Grenzen

- Nur Solana, weil dort fast alle neuen Meme-Coins entstehen.
- Profi-Bots kaufen in Sekunden. Dieser Bot prüft einen Coin meist ein bis drei Minuten nach dem
  Start, weil er erst echte Nachfrage abwartet und Betrug aussortiert.
- TikTok, X und Reddit lassen sich nicht frei abfragen. Trends von dort sieht der Bot erst,
  wenn sie bei Coin-Startern, Google, Bluesky oder KnowYourMeme ankommen.
- Alle Quellen sind kostenlos und können sich ändern oder ausfallen. Der Bot läuft dann mit den
  übrigen weiter und zeigt die Störung an. Fehlen bei einem Coin die Käuferzahlen, steht das in der
  Meldung, denn vorgetäuschter Handel ist dann nicht zu erkennen.
- Der Betrugsfilter erkennt vieles, aber nicht alles.

## Einstellungen

Alle Grenzwerte stehen mit Erklärung in `config.py`, zum Beispiel:

| Einstellung | Bedeutung | Standard |
|---|---|---|
| `AlertConfig.max_per_day` | FRÜH und ERWACHT: ungefähre Meldungen pro Tag, 0 schaltet sie ab | 24 |
| `AlertConfig.min_score` | Weniger Punkte darf eine Meldung ohne starken Anstieg nie haben | 50 |
| `AlertConfig.min_score_at_start` | Mindestpunktzahl, solange Vergleichswerte fehlen | 55 |
| `AlertConfig.take_off` | Was als starker Anstieg gilt (seit der ersten bestandenen Prüfung), von und bis | 2,5- bis 8-fach |
| `AlertConfig.max_take_offs_per_hour` | HEBT AB: Meldungen pro Stunde, 0 schaltet sie ab | höchstens 3 |
| `CandidateConfig.min_mcap_usd` | Kleinster Marktwert, der geprüft wird | 8.000 $ |
| `CandidateConfig.max_mcap_usd` | Darüber gilt ein Coin nicht mehr als früh | 3 Mio. $ |
| `OutcomeConfig.trailing_stop` | Warnung, sobald ein gemeldeter Coin so weit unter seinem Höchststand liegt | 30 % |

Daten und Log liegen im Ordner `memecoin_data`. Wer ihn löscht, löscht auch alles Gelernte.

## Aufbau

```
memecoin_scout/
  main.py          Befehle
  scout.py         Ablauf: finden, filtern, prüfen, melden, nachmessen
  config.py        alle Einstellungen
  storage.py       Datenbank (SQLite)
  data/            Datenquellen (PumpPortal, Pump.fun, Solana, DexScreener, GeckoTerminal, RugCheck, Trends)
  strategy/        Themenwellen, Betrugsfilter, Punkte, Erfolgsmessung, Lernen
  monitoring/      Meldungen, Anzeige, Auswertung
  tests/           Tests, darunter ein kompletter Durchlauf gegen einen simulierten Markt
```

Tests ausführen: `pip install pytest`, dann `python -m pytest memecoin_scout`.
