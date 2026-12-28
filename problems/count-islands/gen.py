def generate(rng, n):
    """n = number of cells (roughly). Returns a list of 0/1 strings."""
    n = max(1, n)
    r = rng.randint(1, max(1, int(n ** 0.5) + 1))
    c = max(1, n // r)
    return ["".join(rng.choice("01") for _ in range(c)) for _ in range(r)]


def format_input(grid):
    return f"{len(grid)} {len(grid[0])}\n" + "\n".join(grid) + "\n"


def is_valid(grid):
    return len(grid) >= 1 and len(grid[0]) >= 1 and all(len(row) == len(grid[0]) for row in grid)
