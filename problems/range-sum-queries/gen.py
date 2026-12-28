def generate(rng, n):
    """n = array length; also n queries."""
    n = max(1, n)
    arr = [rng.randint(-5, 5) for _ in range(n)]
    qs = []
    for _ in range(n):
        l = rng.randint(1, n)
        qs.append((l, rng.randint(l, n)))
    return (arr, qs)


def format_input(case):
    arr, qs = case
    return (f"{len(arr)} {len(qs)}\n{' '.join(map(str, arr))}\n"
            + "".join(f"{l} {r}\n" for l, r in qs))


def is_valid(case):
    arr, qs = case
    return len(arr) >= 1 and len(qs) >= 1 and all(1 <= l <= r <= len(arr) for l, r in qs)


# ---------------------------------------------------------------------------
# Big values (Task 3): small inputs that use the LARGEST numbers the problem allows.
# They catch overflow in C++ (int holds at most 2147483647) and other bugs small numbers hide.
BIG = 10 ** 9


def _big(rng, lo=-BIG, hi=BIG):
    """A number near the edges of [lo, hi] most of the time."""
    return rng.choice([lo, lo + 1, hi - 1, hi, rng.randint(lo, hi)])


def generate_big(rng, n):
    n = max(1, n)
    arr = [_big(rng) for _ in range(n)]
    qs = [(1, n)]
    for _ in range(n - 1):
        l = rng.randint(1, n)
        qs.append((l, rng.randint(l, n)))
    return (arr, qs)
