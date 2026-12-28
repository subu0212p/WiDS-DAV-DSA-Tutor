def generate(rng, n):
    """n = length of each string. A small alphabet makes matches common."""
    a = rng.randint(0, n)
    b = rng.randint(0, n)
    return ("".join(rng.choice("abc") for _ in range(a)), "".join(rng.choice("abc") for _ in range(b)))


def format_input(case):
    s, t = case
    return f"{s}\n{t}\n"


def is_valid(case):
    return all(ch in "abcdefghijklmnopqrstuvwxyz" for x in case for ch in x)
