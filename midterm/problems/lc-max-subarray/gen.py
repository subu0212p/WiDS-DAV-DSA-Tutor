import json

def generate(rng, n):
    return [rng.randint(-10, 10) for _ in range(max(1, n))]

def format_input(a):
    return json.dumps(a, separators=(",", ":")) + "\n"

def is_valid(a):
    return len(a) >= 1
