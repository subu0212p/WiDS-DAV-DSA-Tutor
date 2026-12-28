import json

def generate(rng, n):
    return "".join(rng.choice("()[]") for _ in range(max(1, n)))

def format_input(s):
    return json.dumps(s) + "\n"

def is_valid(s):
    return len(s) >= 1
