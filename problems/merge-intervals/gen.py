def generate(rng, n):
    """n = number of intervals. Small coordinates so intervals touch and overlap a lot."""
    out = []
    for _ in range(max(1, n)):
        l = rng.randint(0, 3 * max(1, n))
        out.append((l, l + rng.randint(0, 4)))
    return out


def format_input(iv):
    return f"{len(iv)}\n" + "".join(f"{l} {r}\n" for l, r in iv)


def is_valid(iv):
    return len(iv) >= 1 and all(0 <= l <= r for l, r in iv)

# No generate_big here: brute.py marks every covered point, so it cannot handle
# coordinates near 10^9. (And merging intervals adds no numbers, so there is nothing to overflow.)
