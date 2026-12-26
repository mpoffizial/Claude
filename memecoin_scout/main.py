"""
Memecoin Scout: command line.

  python -m memecoin_scout                  start the bot
  python -m memecoin_scout report           how good were the alerts?
  python -m memecoin_scout winners          how did successful coins start?
  python -m memecoin_scout check ADDRESS    examine a single coin
  python -m memecoin_scout trends           what is going viral right now?
  python -m memecoin_scout telegram         set up alerts on the phone
"""

import argparse
import asyncio
import logging
import ssl
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

import aiohttp
import certifi

from memecoin_scout.config import ScoutConfig, load_env_file
from memecoin_scout.monitoring.alerts import alert_message, to_plain
from memecoin_scout.monitoring.report import build_report
from memecoin_scout.scout import Scout
from memecoin_scout.storage import Storage
from memecoin_scout.strategy import winners
from memecoin_scout.utils import Clock, fmt_age, is_mint

logger = logging.getLogger("memecoin_scout")


def make_session() -> aiohttp.ClientSession:
    secure = ssl.create_default_context()
    secure.load_verify_locations(certifi.where())   # Python for the Mac comes without any
    return aiohttp.ClientSession(
        connector=aiohttp.TCPConnector(ssl=secure), trust_env=True,
        headers={"User-Agent": "memecoin-scout/1.0"},
    )


def setup_logging(config: ScoutConfig, console: bool) -> None:
    Path(config.data_dir).mkdir(parents=True, exist_ok=True)
    handlers: list = [RotatingFileHandler(
        Path(config.data_dir) / "scout.log", maxBytes=2_000_000, backupCount=2, encoding="utf-8"
    )]
    if console:
        handlers.append(logging.StreamHandler(sys.stdout))
    logging.basicConfig(
        level=logging.INFO, handlers=handlers,
        format="%(asctime)s %(levelname)s %(message)s", datefmt="%d.%m. %H:%M:%S",
    )


# -- commands ---------------------------------------------------------------------

async def run(config: ScoutConfig) -> None:
    """Start the bot and keep it running until Ctrl+C."""
    dashboard = config.dashboard and sys.stdout.isatty()
    if dashboard:
        try:
            from rich.console import Console
            from rich.live import Live
            from memecoin_scout.monitoring.dashboard import render
        except ImportError:
            dashboard = False
    setup_logging(config, console=not dashboard)
    storage = Storage(config.db_path, config.outcome.winner_multiple)
    try:
        async with make_session() as session:
            if dashboard:
                console = Console()
                scout = Scout(config, session, storage, Clock(),
                              lambda text: console.print(text, markup=False, highlight=False))
                with Live(console=console, auto_refresh=False, transient=True) as live:
                    async def refresh_screen() -> None:
                        live.update(render(scout), refresh=True)
                    await scout.run((2, refresh_screen))
            else:
                scout = Scout(config, session, storage, Clock(), logger.info)

                async def log_status() -> None:
                    logger.info(status_line(scout))
                await scout.run((60, log_status))
    finally:
        storage.close()


def status_line(scout: Scout) -> str:
    broken = [f"{name} {status}" for name, status in scout.source_status()
              if status.startswith("gestört")]
    return (
        f"{scout.launches_seen} neue Coins, {len(scout.coins)} unter Beobachtung, "
        f"{scout.examined} genau geprüft, {len(scout.tracker.narratives)} Themenwellen"
        + (f" | {', '.join(broken)}" if broken else "")
    )


def report(config: ScoutConfig) -> None:
    if not Path(config.db_path).exists():
        print("Noch keine Daten. Starte zuerst den Bot: python -m memecoin_scout")
        return
    print(build_report(Storage.copy_of(config.db_path, config.outcome.winner_multiple), config))


async def show_winners(config: ScoutConfig) -> None:
    async with make_session() as session:
        scout = Scout(config, session, Storage(":memory:"), Clock())
        print("Das dauert wegen der Abfragelimits etwa 10 bis 30 Minuten.")
        found = await winners.study(
            scout.gecko, scout.clock, 5,
            lambda text: print(f"\r{text:<60}", end="", flush=True),
        )
        print("\n\n" + winners.describe(found))


async def check(config: ScoutConfig, mint: str) -> None:
    if not is_mint(mint):
        print("Das ist keine gültige Solana-Adresse.")
        return
    async with make_session() as session:
        storage = Storage.copy_of(config.db_path, config.outcome.winner_multiple)
        scout = Scout(config, session, storage, Clock())
        await asyncio.gather(scout.poll_promoted(), scout.poll_trends())
        coin = await scout.check(mint)
    if coin is None:
        print("DexScreener kennt diesen Coin nicht oder antwortet gerade nicht.")
        return
    print(to_plain(alert_message(coin, "PRÜFUNG", scout.clock.now())))
    print("\nPunkte: " + " · ".join(
        f"{part} {have:.0f}/{most:.0f}" for part, (have, most) in coin.card.parts.items()
    ))
    print("\nBetrugsfilter: " + ("bestanden" if not coin.blocks else "DURCHGEFALLEN"))
    for reason in coin.blocks:
        print(f"  ⛔ {reason}")


async def show_trends(config: ScoutConfig) -> None:
    async with make_session() as session:
        storage = Storage.copy_of(config.db_path, config.outcome.winner_multiple)
        scout = Scout(config, session, storage, Clock())
        await scout.poll_trends()
        metas = await scout.dex.trending_metas()
    print("THEMENWELLEN BEI NEUEN COINS")
    for wave in scout.tracker.narratives[:10]:
        print(f"  {wave.label:<32} {wave.launches} Launches in 30 min, {wave.factor:.0f}x normal, "
              f"seit {fmt_age(scout.clock.now() - wave.first_seen)}")
    if not scout.tracker.narratives:
        print("  Keine. Der Bot muss mindestens eine Stunde laufen, um Wellen zu erkennen.")
    print("\nERFOLGREICHE THEMENBEREICHE (DexScreener)")
    for meta in sorted(metas, key=lambda entry: entry["change_h24"], reverse=True)[:10]:
        print(f"  {meta['name']:<32} {meta['change_h24']:+.0f} % in 24 h")
    print("\nTRENDS AUSSERHALB VON KRYPTO")
    for topic in scout.tracker.topics()[:30]:
        print(f"  {topic.label:<60} {topic.source}")


async def setup_telegram(config: ScoutConfig, env_file: Path) -> None:
    """Guided setup: token, first message, test message, saved to .env."""
    token = config.alerts.telegram_token
    if not token:
        print("1. Öffne Telegram und schreibe dem Nutzer @BotFather: /newbot")
        print("2. Gib dem Bot einen Namen. Du bekommst dann ein Token (Zahlen:Buchstaben).")
        token = input("3. Token hier einfügen: ").strip()
    async with make_session() as session:
        notifier = Scout(config, session, Storage(":memory:"), Clock()).notifier
        notifier.token = token
        print("4. Schreibe deinem neuen Bot jetzt in Telegram eine beliebige Nachricht ...")
        chats: list = []
        for _ in range(60):
            chats = await notifier.chats()
            if chats:
                break
            await asyncio.sleep(3)
        if not chats:
            print("Keine Nachricht angekommen. Stimmt das Token? Bitte noch einmal versuchen.")
            return
        notifier.chat_id, name = chats[-1]
        if not await notifier.deliver("✅ Memecoin Scout ist verbunden."):
            print("Die Testnachricht konnte nicht gesendet werden.")
            return
    save_env(env_file, {"TELEGRAM_BOT_TOKEN": token, "TELEGRAM_CHAT_ID": notifier.chat_id})
    print(f"Fertig. Meldungen gehen ab jetzt an {name} (gespeichert in {env_file}).")


def save_env(path: Path, values: dict) -> None:
    """Replace or add KEY=VALUE lines and keep everything else."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    lines = [line for line in lines if line.split("=", 1)[0].strip() not in values]
    lines += [f"{key}={value}" for key, value in values.items()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# -- entry point ------------------------------------------------------------------

COMMANDS = {
    "run": "Bot starten (Standard)",
    "report": "Wie gut waren die Meldungen?",
    "check": "einen Coin prüfen: check ADRESSE",
    "trends": "Was geht gerade viral?",
    "winners": "Wie haben große Coins angefangen?",
    "telegram": "Meldungen aufs Handy einrichten",
}


def parse_arguments(arguments: Optional[list] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m memecoin_scout",
        description="Findet junge Solana-Meme-Coins mit echter Nachfrage und meldet sie.",
        epilog="Befehle:\n" + "\n".join(f"  {c:10} {text}" for c, text in COMMANDS.items()),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("command", nargs="?", default="run", choices=COMMANDS, metavar="befehl",
                        help="siehe unten, ohne Angabe startet der Bot")
    parser.add_argument("address", nargs="?", metavar="adresse", help="nur für check")
    parser.add_argument("--data", default="memecoin_data", metavar="ORDNER",
                        help="Ordner für Datenbank und Log")
    parser.add_argument("--no-dashboard", action="store_true", help="nur Textzeilen ausgeben")
    result = parser.parse_args(arguments)
    if result.command == "check" and not result.address:
        parser.error("Bitte die Adresse des Coins angeben: check ADRESSE")
    return result


def main() -> None:
    for stream in (sys.stdout, sys.stderr):     # emoji would crash older Windows consoles
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    arguments = parse_arguments()
    env_file = Path(".env")
    load_env_file(str(env_file))
    config = ScoutConfig(data_dir=arguments.data, dashboard=not arguments.no_dashboard)
    command = arguments.command
    try:
        if command == "report":
            report(config)
        elif command == "winners":
            asyncio.run(show_winners(config))
        elif command == "check":
            asyncio.run(check(config, arguments.address))
        elif command == "trends":
            asyncio.run(show_trends(config))
        elif command == "telegram":
            asyncio.run(setup_telegram(config, env_file))
        else:
            asyncio.run(run(config))
    except KeyboardInterrupt:
        print("\nBeendet.")


if __name__ == "__main__":
    main()
