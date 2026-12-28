def generate(rng, n):
    """n = number of items. Keep n <= 12 for the brute force (it tries every subset)."""
    n = max(1, n)
    items = [(rng.randint(1, 6), rng.randint(0, 10)) for _ in range(n)]
    return (rng.randint(0, 3 * n), items)


def format_input(case):
    W, items = case
    return f"{len(items)} {W}\n" + "".join(f"{w} {v}\n" for w, v in items)


def is_valid(case):
    W, items = case
    return W >= 0 and len(items) >= 1 and all(w >= 1 and v >= 0 for w, v in items)
