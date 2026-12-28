def generate(rng, n):
    """n = string length. Half the time we build a balanced string, then maybe break it."""
    if rng.random() < 0.5:
        return "".join(rng.choice("()[]{}") for _ in range(n))
    out, stack = [], []
    for _ in range(n):
        if stack and rng.random() < 0.5:
            out.append({"(": ")", "[": "]", "{": "}"}[stack.pop()])
        else:
            ch = rng.choice("([{")
            stack.append(ch)
            out.append(ch)
    return "".join(out)


def format_input(s):
    return s + "\n"


def is_valid(s):
    return all(ch in "()[]{}" for ch in s)
