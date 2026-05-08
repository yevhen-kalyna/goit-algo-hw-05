"""Three classic substring search algorithms.

All functions return the 0-based index of the first occurrence of `pattern`
inside `text`, or -1 if the pattern is not found. An empty pattern returns 0.
"""

from __future__ import annotations


def boyer_moore_search(text: str, pattern: str) -> int:
    """Boyer-Moore search using the bad-character heuristic."""
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    if m > n:
        return -1

    bad_char: dict[str, int] = {ch: i for i, ch in enumerate(pattern)}

    s = 0
    while s <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[s + j]:
            j -= 1
        if j < 0:
            return s
        bad = bad_char.get(text[s + j], -1)
        s += max(1, j - bad)
    return -1


def _compute_lps(pattern: str) -> list[int]:
    """Longest-proper-prefix-also-suffix table used by KMP."""
    m = len(pattern)
    lps = [0] * m
    length = 0
    i = 1
    while i < m:
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length != 0:
            length = lps[length - 1]
        else:
            lps[i] = 0
            i += 1
    return lps


def kmp_search(text: str, pattern: str) -> int:
    """Knuth-Morris-Pratt search using the prefix-function (LPS) table."""
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    if m > n:
        return -1

    lps = _compute_lps(pattern)
    i = j = 0
    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1
            if j == m:
                return i - j
        elif j != 0:
            j = lps[j - 1]
        else:
            i += 1
    return -1


def rabin_karp_search(
    text: str,
    pattern: str,
    base: int = 256,
    prime: int = 1_000_000_007,
) -> int:
    """Rabin-Karp search using a polynomial rolling hash."""
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    if m > n:
        return -1

    high_order = pow(base, m - 1, prime)
    pattern_hash = 0
    window_hash = 0
    for k in range(m):
        pattern_hash = (pattern_hash * base + ord(pattern[k])) % prime
        window_hash = (window_hash * base + ord(text[k])) % prime

    for i in range(n - m + 1):
        if pattern_hash == window_hash and text[i : i + m] == pattern:
            return i
        if i < n - m:
            window_hash = (
                (window_hash - ord(text[i]) * high_order) * base
                + ord(text[i + m])
            ) % prime
            if window_hash < 0:
                window_hash += prime
    return -1


ALGORITHMS = {
    "Boyer-Moore": boyer_moore_search,
    "Knuth-Morris-Pratt": kmp_search,
    "Rabin-Karp": rabin_karp_search,
}
