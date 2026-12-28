def generate(rng, n):
    """n = array length. Returns (sorted array, x)."""
    n = max(1, n)
    arr = sorted(rng.randint(0, 6) for _ in range(n))
    return (arr, rng.randint(-1, 7))


def format_input(case):
    arr, x = case
    return f"{len(arr)} {x}\n{' '.join(map(str, arr))}\n"


def is_valid(case):
    arr, x = case
    return len(arr) >= 1 and arr == sorted(arr)


# ---------------------------------------------------------------------------
# Big values (Task 3): small inputs that use the LARGEST numbers the problem allows.
# They catch overflow in C++ (int holds at most 2147483647) and other bugs small numbers hide.
BIG = 10 ** 9


def _big(rng, lo=-BIG, hi=BIG):
    """A number near the edges of [lo, hi] most of the time."""
    return rng.choice([lo, lo + 1, hi - 1, hi, rng.randint(lo, hi)])


def generate_big(rng, n):
    arr = sorted(_big(rng) for _ in range(max(1, n)))
    return (arr, rng.choice(arr + [_big(rng)]))
