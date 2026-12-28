def generate(rng, n):
    """n = number of vertices; up to about 3n edges. Returns (n, edges).
    Small graphs are often disconnected on purpose ("-1" cases find bugs). From n = 50 on we
    always add a random spanning tree, so vertex n is reachable and timing measures real work."""
    n = max(1, n)
    edges = []
    if n >= 50 or rng.random() < 0.5:
        order = list(range(2, n + 1))
        rng.shuffle(order)
        seen = [1]
        for v in order:
            edges.append((rng.choice(seen), v, rng.randint(0, 9)))
            seen.append(v)
    m = rng.randint(0, 2 * n)
    edges += [(rng.randint(1, n), rng.randint(1, n), rng.randint(0, 9)) for _ in range(m)]
    rng.shuffle(edges)
    return (n, edges)


def format_input(case):
    n, edges = case
    return f"{n} {len(edges)}\n" + "".join(f"{u} {v} {w}\n" for u, v, w in edges)


def is_valid(case):
    n, edges = case
    return n >= 1 and all(1 <= u <= n and 1 <= v <= n and w >= 0 for u, v, w in edges)


# ---------------------------------------------------------------------------
# Big values (Task 3): small inputs that use the LARGEST numbers the problem allows.
# They catch overflow in C++ (int holds at most 2147483647) and other bugs small numbers hide.
BIG = 10 ** 9


def _big(rng, lo=-BIG, hi=BIG):
    """A number near the edges of [lo, hi] most of the time."""
    return rng.choice([lo, lo + 1, hi - 1, hi, rng.randint(lo, hi)])


def generate_big(rng, n):
    """A path 1 - 2 - ... - n with huge weights, plus a few random extra edges."""
    n = max(2, n)
    edges = [(v, v + 1, _big(rng, 0, BIG)) for v in range(1, n)]
    edges += [(rng.randint(1, n), rng.randint(1, n), _big(rng, 0, BIG)) for _ in range(rng.randint(0, n))]
    rng.shuffle(edges)
    return (n, edges)
