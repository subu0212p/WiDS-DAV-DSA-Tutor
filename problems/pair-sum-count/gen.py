def generate(rng, n):
    """n = array length. Returns (array, k)."""
    n = max(1, n)
    return ([rng.randint(-5, 5) for _ in range(n)], rng.randint(-6, 6))


def format_input(case):
    arr, k = case
    return f"{len(arr)} {k}\n{' '.join(map(str, arr))}\n"


def is_valid(case):
    return len(case[0]) >= 1


# ---------------------------------------------------------------------------
# Big values (Task 3): small inputs that use the LARGEST numbers the problem allows.
# They catch overflow in C++ (int holds at most 2147483647) and other bugs small numbers hide.
BIG = 10 ** 9


def _big(rng, lo=-BIG, hi=BIG):
    """A number near the edges of [lo, hi] most of the time."""
    return rng.choice([lo, lo + 1, hi - 1, hi, rng.randint(lo, hi)])


def generate_big(rng, n):
    arr = [_big(rng) for _ in range(max(1, n))]
    sums = [a + b for a in arr for b in arr if abs(a + b) <= BIG]
    return (arr, rng.choice(sums + [_big(rng)]))
