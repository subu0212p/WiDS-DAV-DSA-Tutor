import json

def generate(rng, n):
    nums = sorted(rng.sample(range(-10, 11), min(21, max(1, n))))
    return (nums, rng.randint(-12, 12))

def format_input(case):
    nums, t = case
    return json.dumps(nums, separators=(",", ":")) + "\n" + json.dumps(t) + "\n"

def is_valid(case):
    return len(case[0]) >= 1
