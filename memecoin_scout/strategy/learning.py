"""
Learning: what did the winners have in common, measured on your own data?

lift_table()    compares, for every feature, how often coins within a value
                range won with the average of all candidates.
train()         fits a small logistic regression on the older coins and judges
                it on the newest ones, which it has never seen. It joins the
                score only if it clearly improves it there.
winner_words()  themes that produced more winners than usual lately.
proven_wallets() wallets that bought winners early more often than chance.
"""

import math
from dataclasses import dataclass
from typing import Optional

import numpy as np

from memecoin_scout.config import LearningConfig
from memecoin_scout.names import name_keys
from memecoin_scout.strategy.scoring import FEATURES, feature_value

STRICT_Z = 2.8          # about 90 value ranges are tested at once, so be strict
RIDGE = 20.0            # strong regularisation: winners are rare
MIN_AUC = 0.60          # 0.5 is guessing, 1.0 is perfect
MIN_LIFT = 1.5          # top tenth must win at least this much more often than average
WALLET_PRIOR = 20       # imaginary average buys, so a lucky streak does not count


# -- comparing winners with the rest ----------------------------------------------

@dataclass
class Lift:
    feature: str
    low: Optional[float]        # value range (low, high], None = open end
    high: Optional[float]
    samples: int
    win_rate: float
    lift: float                 # win rate relative to the average
    reliable: bool              # unlikely to be chance


def wilson(wins: int, total: int, z: float = 1.96) -> tuple:
    """Confidence interval for a win rate."""
    rate = wins / total
    center = rate + z * z / (2 * total)
    spread = z * math.sqrt(rate * (1 - rate) / total + z * z / (4 * total * total))
    scale = 1 + z * z / total
    return max(0.0, (center - spread) / scale), min(1.0, (center + spread) / scale)


def lift_table(features: list, won: np.ndarray, min_samples: int = 20) -> list:
    """Split every feature into thirds and compare their win rates. Best first."""
    base = won.mean() if len(won) else 0.0
    if base == 0:
        return []
    table = []
    for name in FEATURES:
        known = np.array([f.get(name) is not None for f in features])
        if known.sum() < min_samples:
            continue
        values = np.array([f[name] for f, ok in zip(features, known) if ok], dtype=float)
        wins = won[known]
        edges = np.unique(np.quantile(values, [1 / 3, 2 / 3]))
        group = np.searchsorted(edges, values, side="left")
        for index in range(len(edges) + 1):
            inside = group == index
            count = int(inside.sum())
            if count < min_samples or count == len(values):
                continue
            rate = wins[inside].mean()
            low, high = wilson(int(wins[inside].sum()), count, STRICT_Z)
            table.append(Lift(
                feature=name,
                low=float(edges[index - 1]) if index > 0 else None,
                high=float(edges[index]) if index < len(edges) else None,
                samples=count,
                win_rate=float(rate),
                lift=float(rate / base),
                reliable=bool(low > base or high < base),
            ))
    return sorted(table, key=lambda row: row.lift, reverse=True)


# -- model ------------------------------------------------------------------------

@dataclass
class Model:
    names: list
    medians: list
    means: list
    stds: list
    weights: list           # the first entry is the intercept
    quantiles: list         # predictions for the training coins, to rank new ones

    def probabilities(self, features: list) -> np.ndarray:
        x = _matrix(features, self.names)
        x = np.where(np.isnan(x), self.medians, x)
        z = np.clip((x - np.array(self.means)) / np.array(self.stds), -4, 4)
        return _sigmoid(self.weights[0] + z @ np.array(self.weights[1:]))

    def ranks(self, features: list) -> np.ndarray:
        """0 to 100: share of the training coins that looked worse."""
        return np.searchsorted(self.quantiles, self.probabilities(features)) / len(
            self.quantiles) * 100


def _matrix(features: list, names: list) -> np.ndarray:
    return np.array(
        [[feature_value(name, f.get(name)) for name in names] for f in features], dtype=float
    ).reshape(len(features), len(names))


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-np.clip(x, -30, 30)))


def fit(features: list, won: np.ndarray) -> Model:
    """Logistic regression with ridge penalty, solved by Newton's method."""
    names = list(FEATURES)
    x = _matrix(features, names)
    medians = np.array([
        np.median(column[~np.isnan(column)]) if (~np.isnan(column)).any() else 0.0
        for column in x.T
    ])
    x = np.where(np.isnan(x), medians, x)
    means, stds = x.mean(axis=0), x.std(axis=0)
    stds[stds < 1e-9] = 1.0
    design = np.column_stack([np.ones(len(x)), np.clip((x - means) / stds, -4, 4)])

    penalty = RIDGE * np.eye(design.shape[1])
    penalty[0, 0] = 0.0
    weights = np.zeros(design.shape[1])
    weights[0] = math.log(won.mean() / (1 - won.mean()))
    for _ in range(50):
        p = _sigmoid(design @ weights)
        gradient = design.T @ (p - won) + penalty @ weights
        hessian = (design.T * (p * (1 - p))) @ design + penalty
        step = np.linalg.solve(hessian, gradient)
        weights -= step
        if np.abs(step).max() < 1e-6:
            break
    quantiles = np.quantile(_sigmoid(design @ weights), np.linspace(0, 1, 101))
    return Model(names, *(array.tolist() for array in (medians, means, stds, weights, quantiles)))


def combine(points, rank):
    """Hand-made score and model count half each."""
    return 0.5 * points + 0.5 * rank


# -- honest evaluation ------------------------------------------------------------

def auc(scores: np.ndarray, won: np.ndarray) -> float:
    """Chance that a random winner is ranked above a random loser."""
    _, inverse, counts = np.unique(scores, return_inverse=True, return_counts=True)
    ranks = (np.cumsum(counts) - (counts - 1) / 2)[inverse]     # ties share their mean rank
    winners, losers = won.sum(), (1 - won).sum()
    return float((ranks[won == 1].sum() - winners * (winners + 1) / 2) / (winners * losers))


def top_lift(scores: np.ndarray, won: np.ndarray) -> float:
    """Win rate of the best tenth relative to the average."""
    if won.sum() == 0:
        return 0.0
    best = np.argsort(-scores, kind="stable")[:max(1, len(scores) // 10)]
    return float(won[best].mean() / won.mean())


def train(rows: list, config: LearningConfig, winner_multiple: float,
          horizon_seconds: float) -> tuple:
    """
    Returns (evaluation, model). The model is None while there is not enough
    data or while it does not beat the hand-made score on unseen coins.
    """
    rows = sorted((row for row in rows if not row["blocks"]), key=lambda row: row["ts"])
    features = [row["features"] for row in rows]
    times = np.array([row["ts"] for row in rows], dtype=float)
    points = np.array([row["points"] for row in rows], dtype=float)
    won = np.array([row["max_multiple"] >= winner_multiple for row in rows], dtype=float)

    result = {"samples": len(rows), "winners": int(won.sum()), "active": False}
    if len(rows) < config.min_samples or won.sum() < config.min_winners:
        return result, None

    split = times[int(len(rows) * (1 - config.test_share))]
    # Leave a gap, otherwise training coins would overlap the test period
    old, new = times < split - horizon_seconds, times >= split
    result["test_samples"], result["test_winners"] = int(new.sum()), int(won[new].sum())
    enough = won[old].sum() >= config.min_winners / 2 and won[old].sum() < old.sum()
    if won[new].sum() < config.min_test_winners or not enough:
        return result, None

    pick = lambda mask: [f for f, ok in zip(features, mask) if ok]      # noqa: E731
    trial = fit(pick(old), won[old])
    combined = combine(points[new], trial.ranks(pick(new)))
    random = np.random.default_rng(0)
    lifts = []
    for _ in range(500):
        sample = random.integers(0, new.sum(), new.sum())
        lifts.append(top_lift(combined[sample], won[new][sample]))
    result |= {
        "base_rate": float(won[new].mean()),
        "auc_points": auc(points[new], won[new]),
        "auc_model": auc(combined, won[new]),
        "lift_points": top_lift(points[new], won[new]),
        "lift_model": top_lift(combined, won[new]),
        "lift_low": float(np.quantile(lifts, 0.05)),
    }
    result["active"] = bool(
        result["auc_model"] >= max(MIN_AUC, result["auc_points"])
        and result["lift_model"] >= max(MIN_LIFT, result["lift_points"])
        and result["lift_low"] > 1
    )
    # The recipe is proven, so the model in use may learn from the newest coins too
    return result, fit(features, won) if result["active"] else None


# -- themes and wallets -----------------------------------------------------------

def winner_words(rows: list, winner_multiple: float) -> dict:
    """Name part -> how much more often its coins won. Only clear cases."""
    if not rows:
        return {}
    base = sum(row["max_multiple"] >= winner_multiple for row in rows) / len(rows)
    record: dict = {}
    for row in rows:
        for key in name_keys(row["name"] or "", row["symbol"] or ""):
            total, wins = record.get(key, (0, 0))
            record[key] = (total + 1, wins + (row["max_multiple"] >= winner_multiple))
    result = {}
    for key, (total, wins) in record.items():
        if total >= 5 and wins >= 2:
            lift = (wins + 5 * base) / (total + 5) / base
            if lift >= 1.5:
                result[key] = round(lift, 2)
    return result


def proven_wallets(records: list, base_rate: float) -> set:
    """Wallets whose early buys won at least twice as often as the average candidate."""
    if base_rate <= 0:
        return set()
    return {
        row["wallet"] for row in records
        if (row["wins"] + WALLET_PRIOR * base_rate) / (row["buys"] + WALLET_PRIOR)
        >= 2 * base_rate
    }
