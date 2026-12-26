"""
The honest part: how good were the alerts really?

Alerts are compared with all candidates and with the coins the scam filter
rejected. If the alerts are not better than the average candidate, the bot has
no edge, and this report says so.
"""

import time

import numpy as np

from memecoin_scout.config import ScoutConfig
from memecoin_scout.storage import Storage
from memecoin_scout.strategy.learning import lift_table, wilson
from memecoin_scout.strategy.scoring import FEATURES
from memecoin_scout.utils import clean_text

YES_NO = {"telegram", "twitter", "website", "boosted", "migrated"}
MIN_FOR_VERDICT = 30


def percent(value: float) -> str:
    return f"{value * 100:.0f} %" if value >= 0.1 or value == 0 else f"{value * 100:.1f} %"


def build_report(storage: Storage, config: ScoutConfig) -> str:
    winner = config.outcome.winner_multiple
    hours = config.outcome.horizon_hours
    snapshots = storage.settled_snapshots()
    passed = [row for row in snapshots if not row["blocks"]]
    blocked = [row for row in snapshots if row["blocks"]]
    alerts = [dict(row) for row in storage.alerts()]
    settled = [row for row in alerts if row["settled"] == 1]

    lines = [
        "MEMECOIN SCOUT: AUSWERTUNG", "=" * 74,
        f"Coins gesehen (letzte 7 Tage): {storage.count_coins():,}".replace(",", "."),
        f"Coins mit echter Nachfrage, Ergebnis nach {hours:.0f} h gemessen: {len(snapshots)}",
        f"Meldungen: {len(alerts)}, davon ausgewertet: {len(settled)}",
        "",
        f"ERGEBNIS NACH {hours:.0f} STUNDEN",
        "Einstieg eine Minute nach dem Signal, Höchstkurse müssen gehalten haben.",
        "",
        f"{'':<28}{'Anzahl':>7}{'≥2x':>7}{f'≥{winner:.0f}x':>7}{'≥10x':>7}{'−80 %':>7}{'Regel*':>9}",
    ]
    kinds = sorted({row["kind"] for row in settled})
    for label, rows in (
        ("Gemeldet", settled),
        *((f"  davon {kind}", [row for row in settled if row["kind"] == kind]) for kind in kinds),
        ("Alle geprüften Kandidaten", passed),
        ("Vom Betrugsfilter gestoppt", blocked),
    ):
        lines.append(_result_row(label, rows, winner))
    lines += [
        "",
        "* Durchschnittlicher Gewinn je Einsatz, wenn man jedes Mal gleich viel gekauft,",
        f"  bei 2x die Hälfte verkauft und den Rest {config.outcome.trailing_stop * 100:.0f} % unter "
        f"dem Höchststand oder nach {hours:.0f} h",
        f"  verkauft hätte, abzüglich {config.outcome.cost_per_side * 100:.0f} % Kosten je Kauf "
        "und Verkauf.",
        "",
        *_verdict(settled, passed, winner),
    ]
    if alerts:
        lines += ["", "BESTE MELDUNGEN"]
        for row in sorted(alerts, key=lambda row: row["peak_multiple"], reverse=True)[:5]:
            lines.append(_alert_row(row))
    lines += ["", *_patterns(passed, winner), "", *_model(storage, config, passed)]
    return "\n".join(lines)


def _result_row(label: str, rows: list, winner: float) -> str:
    if not rows:
        return f"{label:<28}{0:>7}{'–':>7}{'–':>7}{'–':>7}{'–':>7}{'–':>9}"
    best = np.array([row["max_multiple"] for row in rows])
    end = np.array([row["end_multiple"] for row in rows])
    cells = [(best >= 2).mean(), (best >= winner).mean(), (best >= 10).mean(), (end <= 0.2).mean()]
    profit = np.mean([row["exit_return"] for row in rows])
    return (
        f"{label:<28}{len(rows):>7}" + "".join(f"{percent(cell):>7}" for cell in cells)
        + f"{profit * 100:>+7.0f} %"
    )


def _verdict(alerts: list, everyone: list, winner: float) -> list:
    """One for each kind of report, because they are very different bets."""
    lines = ["URTEIL"]
    for kind in sorted({row["kind"] for row in alerts}):
        won = [row["max_multiple"] >= winner for row in alerts if row["kind"] == kind]
        if len(won) < MIN_FOR_VERDICT or not everyone:
            lines.append(f"  {kind}: noch nicht möglich, erst {len(won)} von {MIN_FOR_VERDICT} "
                         "Meldungen ausgewertet.")
            continue
        low, high = wilson(sum(won), len(won))
        base = np.mean([row["max_multiple"] >= winner for row in everyone])
        if low > base:
            words = "Messbar besser als der Durchschnitt aller Kandidaten."
        elif high < base:
            words = "Schlechter als der Durchschnitt aller Kandidaten. Nicht nutzen!"
        else:
            words = "Ein Vorteil ist bisher nicht nachweisbar."
        lines += [
            f"  {kind}: {words}",
            f"    Mindestens {winner:.0f}x schafften {percent(np.mean(won))}, der wahre Wert liegt "
            f"vermutlich zwischen {percent(low)} und {percent(high)}.",
            f"    Bei allen Kandidaten zusammen waren es {percent(base)}.",
        ]
    if len(lines) == 1:
        lines.append(f"  Noch nicht möglich. Das geht ab {MIN_FOR_VERDICT} ausgewerteten Meldungen "
                     "einer Art.")
    return lines


def _alert_row(row: dict) -> str:
    when = time.strftime("%d.%m. %H:%M", time.localtime(row["ts"]))
    name = clean_text(row["name"], 24)
    return (
        f"  {when}  {row['kind']:<8} {name:<24}  höchstens {row['peak_multiple']:.1f}x, "
        f"zuletzt {row['last_multiple']:.2f}x"
    )


def describe_range(feature: str, low, high) -> str:
    if feature in YES_NO:
        return "ja" if low is not None else "nein"
    def show(x): return f"{x:.0f}" if abs(x) >= 20 else f"{x:.2g}"     # noqa: E704
    if low is None:
        return f"bis {show(high)}"
    return f"über {show(low)}" if high is None else f"{show(low)} bis {show(high)}"


def _patterns(rows: list, winner: float) -> list:
    """What did the winners have in common?"""
    lines = [f"WAS GEWINNER (≥{winner:.0f}x) GEMEINSAM HATTEN"]
    won = np.array([row["max_multiple"] >= winner for row in rows], dtype=float)
    table = lift_table([row["features"] for row in rows], won)
    if not table or won.sum() < 10:
        return lines + [
            f"  Noch zu wenig Daten ({int(won.sum())} Gewinner, ab 10 wird ausgewertet)."
        ]
    reliable = [row for row in table if row.reliable]
    shown = reliable or table[:5]
    if not reliable:
        lines.append("  Noch nichts statistisch belastbar, bisher nur Tendenzen:")
    lines.append(f"  {'Merkmal':<34}{'Bereich':<18}{'Coins':>6}{'Quote':>8}{'Faktor':>8}")
    for row in shown[:16]:
        lines.append(
            f"  {FEATURES[row.feature]:<34}"
            f"{describe_range(row.feature, row.low, row.high):<18}"
            f"{row.samples:>6}{percent(row.win_rate):>8}{row.lift:>7.1f}x"
        )
    return lines


def _model(storage: Storage, config: ScoutConfig, rows: list) -> list:
    lines = ["LERNMODELL"]
    result = storage.get_meta("evaluation")
    if not result or "auc_model" not in result:
        need = config.learning
        winners = sum(row["max_multiple"] >= config.outcome.winner_multiple for row in rows)
        return lines + [
            f"  Sammelt noch Daten: {len(rows)} von mindestens {need.min_samples} Coins, "
            f"{winners} von mindestens {need.min_winners} Gewinnern."
        ]
    lines.append("  AKTIV: fließt zur Hälfte in die Punktzahl ein." if result["active"] else
                 "  Nicht aktiv: auf neuen Coins nicht klar besser als das Punktesystem.")
    lines.append(
        f"  Test auf {result['test_samples']} neuen Coins: Das beste Zehntel gewann "
        f"{result['lift_model']:.1f}x so oft wie der Durchschnitt "
        f"(Punktesystem allein {result['lift_points']:.1f}x)."
    )
    return lines
