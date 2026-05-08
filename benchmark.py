"""Benchmark Boyer-Moore, KMP, and Rabin-Karp on the two course articles.

For each (text, pattern) pair we run every algorithm with ``timeit.repeat``
and report the per-call time computed from the fastest of the repeats. The
script prints a results table per article plus an overall summary that picks
the fastest algorithm for each text and across both texts.
"""

from __future__ import annotations

import timeit
from pathlib import Path

from search_algorithms import ALGORITHMS

REPEAT = 5
NUMBER = 10

ARTICLE_DIR = Path(__file__).parent
ARTICLES: dict[str, Path] = {
    "Article 1": ARTICLE_DIR / "article_1.txt",
    "Article 2": ARTICLE_DIR / "article_2.txt",
}

PATTERNS: dict[str, dict[str, str]] = {
    "Article 1": {
        "existing": "алгоритм",
        "fake": "квантовий_суперкомпілятор_42",
    },
    "Article 2": {
        "existing": "рекомендаційної системи",
        "fake": "блокчейн_нейроінтерфейс_42",
    },
}


def measure(func, text: str, pattern: str) -> float:
    """Return the best per-call time in seconds for func(text, pattern)."""
    timer = timeit.Timer(lambda: func(text, pattern))
    times = timer.repeat(repeat=REPEAT, number=NUMBER)
    return min(times) / NUMBER


def format_seconds(seconds: float) -> str:
    """Render a duration in the most readable unit."""
    if seconds >= 1e-3:
        return f"{seconds * 1e3:8.3f} ms"
    if seconds >= 1e-6:
        return f"{seconds * 1e6:8.3f} µs"
    return f"{seconds * 1e9:8.3f} ns"


def run() -> dict[tuple[str, str, str], float]:
    """Run all algorithms on all (article, pattern_kind) pairs."""
    results: dict[tuple[str, str, str], float] = {}

    for article_name, article_path in ARTICLES.items():
        text = article_path.read_text(encoding="utf-8")
        print(f"\n=== {article_name}  (length: {len(text):,} chars) ===")

        patterns = PATTERNS[article_name]
        for kind, pattern in patterns.items():
            print(
                f"\n  Pattern [{kind}] = {pattern!r} (len={len(pattern)})"
            )

            for algo_name, fn in ALGORITHMS.items():
                position = fn(text, pattern)
                seconds = measure(fn, text, pattern)
                results[(article_name, kind, algo_name)] = seconds
                print(
                    f"    {algo_name:<20s}  {format_seconds(seconds)}  "
                    f"(found at index {position})"
                )

    return results


def winners_per_article(
    results: dict[tuple[str, str, str], float],
) -> dict[str, tuple[str, float]]:
    """For each article, sum times across pattern kinds and pick the winner."""
    totals: dict[tuple[str, str], float] = {}
    for (article, _kind, algo), seconds in results.items():
        totals[(article, algo)] = totals.get((article, algo), 0.0) + seconds

    winners: dict[str, tuple[str, float]] = {}
    for article in ARTICLES:
        algo_totals = {
            algo: total
            for (a, algo), total in totals.items()
            if a == article
        }
        best_algo = min(algo_totals, key=algo_totals.get)
        winners[article] = (best_algo, algo_totals[best_algo])
    return winners


def overall_winner(
    results: dict[tuple[str, str, str], float],
) -> tuple[str, float]:
    """Sum every measurement per algorithm and pick the global winner."""
    totals: dict[str, float] = {}
    for (_article, _kind, algo), seconds in results.items():
        totals[algo] = totals.get(algo, 0.0) + seconds
    best_algo = min(totals, key=totals.get)
    return best_algo, totals[best_algo]


def print_summary(results: dict[tuple[str, str, str], float]) -> None:
    print("\n=== Summary ===")
    for article, (algo, total) in winners_per_article(results).items():
        print(f"  {article}: fastest = {algo}  (sum {format_seconds(total)})")

    algo, total = overall_winner(results)
    print(f"  Overall fastest: {algo}  (sum {format_seconds(total)})")


if __name__ == "__main__":
    results = run()
    print_summary(results)
