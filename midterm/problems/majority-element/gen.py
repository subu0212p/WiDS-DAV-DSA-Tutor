def generate(rng, n):
    return [rng.randint(0, 2) for _ in range(max(1, n))]

def format_input(a):
    return f"{len(a)}\n{' '.join(map(str, a))}\n"

def is_valid(a):
    return len(a) >= 1
