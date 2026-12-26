"""
Coin names: break them into words, so "Official MooDeng 🦛", "moo deng" and
"$MOODENG" are recognised as the same topic.
"""

import re
import unicodedata
from functools import lru_cache

from memecoin_scout.utils import clean_text

STOP_WORDS = frozenset(
    "the a an of on in to and for is it its my we you by with from at be this that "
    "official real original og new coin token meme memes memecoin crypto sol solana "
    "pump fun pumpfun inu cto dao".split()
)
_CAMEL_CASE = re.compile(r"(?<=[a-z])(?=[A-Z])")


@lru_cache(maxsize=50_000)
def words(text: str) -> tuple:
    """'Official MooDeng 🦛' -> ('moo', 'deng')"""
    plain = "".join(
        ch for ch in unicodedata.normalize("NFKD", text) if unicodedata.category(ch) != "Mn"
    )
    plain = _CAMEL_CASE.sub(" ", unicodedata.normalize("NFC", plain)).lower()
    return tuple(word for word in re.findall(r"[^\W_]+", plain) if word not in STOP_WORDS)


def _is_key(key: str) -> bool:
    return len(key) >= 3 or (len(key) == 2 and (key.isdigit() or not key.isascii()))


@lru_cache(maxsize=50_000)
def name_keys(name: str, symbol: str = "") -> frozenset:
    """All spellings under which a coin can match a topic: moo, deng, moodeng."""
    parts = words(name)
    keys = {
        "".join(parts[i:i + size]) for size in (1, 2, 3) for i in range(len(parts) - size + 1)
    }
    keys |= {"".join(parts), "".join(words(symbol))}
    return frozenset(key for key in keys if _is_key(key))


def spelling(key: str, name: str) -> str:
    """How a name writes the key: moodeng in 'Baby Moo Deng' -> 'moo deng'"""
    parts = words(name)
    for size in (1, 2, 3, len(parts)):
        for i in range(len(parts) - size + 1):
            if "".join(parts[i:i + size]) == key:
                return clean_text(" ".join(parts[i:i + size]))
    return ""
