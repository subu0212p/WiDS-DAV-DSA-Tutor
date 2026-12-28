def generate(rng, n):
    return [rng.randint(-8, 8) for _ in range(max(2, n))]

def format_input(a):
    return f"{len(a)}\n{' '.join(map(str, a))}\n"

def is_valid(a):
    return len(a) >= 2
