def generate(rng, n):
    """n = array length. Returns (array, k)."""
    n = max(1, n)
    return ([rng.randint(-5, 5) for _ in range(n)], rng.randint(1, n))


def format_input(case):
    arr, k = case
    return f"{len(arr)} {k}\n{' '.join(map(str, arr))}\n"


def is_valid(case):
    arr, k = case
    return 1 <= k <= len(arr)


# ---------------------------------------------------------------------------
# Big values (Task 3): small inputs that use the LARGEST numbers the problem allows.
# They catch overflow in C++ (int holds at most 2147483647) and other bugs small numbers hide.
BIG = 10 ** 9


def _big(rng, lo=-BIG, hi=BIG):
    """A number near the edges of [lo, hi] most of the time."""
    return rng.choice([lo, lo + 1, hi - 1, hi, rng.randint(lo, hi)])


def generate_big(rng, n):
    n = max(1, n)
    return ([_big(rng) for _ in range(n)], rng.randint(1, n))
