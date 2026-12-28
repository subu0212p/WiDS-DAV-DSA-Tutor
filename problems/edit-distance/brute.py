import sys
from functools import lru_cache
lines = sys.stdin.read().split("\n")
s = lines[0].strip() if len(lines) > 0 else ""
t = lines[1].strip() if len(lines) > 1 else ""


@lru_cache(maxsize=None)
def d(i, j):
    """Edit distance between s[i:] and t[j:], straight from the definition."""
    if i == len(s):
        return len(t) - j
    if j == len(t):
        return len(s) - i
    if s[i] == t[j]:
        return d(i + 1, j + 1)
    return 1 + min(d(i + 1, j), d(i, j + 1), d(i + 1, j + 1))


print(d(0, 0))
