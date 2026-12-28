def generate(rng, n):
    """n = array length. Small values on purpose: they make ties and edge cases likely."""
    return [rng.randint(-10, 10) for _ in range(max(1, n))]

def format_input(arr):
    return f"{len(arr)}\n{' '.join(map(str, arr))}\n"

def is_valid(arr):
    return len(arr) >= 1


# ---------------------------------------------------------------------------
# Big values (Task 3): small inputs that use the LARGEST numbers the problem allows.
# They catch overflow in C++ (int holds at most 2147483647) and other bugs small numbers hide.
BIG = 10 ** 9


def _big(rng, lo=-BIG, hi=BIG):
    """A number near the edges of [lo, hi] most of the time."""
    return rng.choice([lo, lo + 1, hi - 1, hi, rng.randint(lo, hi)])


def generate_big(rng, n):
    return [_big(rng) for _ in range(max(1, n))]
