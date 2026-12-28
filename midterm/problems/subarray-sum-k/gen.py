def generate(rng, n):
    n = max(1, n)
    return (rng.randint(-4, 6), [rng.randint(-3, 4) for _ in range(n)])

def format_input(case):
    k, a = case
    return f"{len(a)} {k}\n{' '.join(map(str, a))}\n"

def is_valid(case):
    return len(case[1]) >= 1
