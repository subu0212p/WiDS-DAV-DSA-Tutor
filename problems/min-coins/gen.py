def generate(rng, n):
    """n = number of coins. The target grows with n."""
    n = max(1, n)
    coins = rng.sample(range(1, 3 * n + 3), n)
    return (coins, rng.randint(0, 6 * n))


def format_input(case):
    coins, s = case
    return f"{len(coins)} {s}\n{' '.join(map(str, coins))}\n"


def is_valid(case):
    coins, s = case
    return len(coins) >= 1 and s >= 0 and len(set(coins)) == len(coins) and min(coins) >= 1
