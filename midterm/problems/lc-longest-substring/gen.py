import json

def generate(rng, n):
    return "".join(rng.choice("abc") for _ in range(max(0, n)))

def format_input(s):
    return json.dumps(s) + "\n"

def is_valid(s):
    return True
