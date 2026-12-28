import sys
lines = sys.stdin.read().split("\n")
s = lines[0].strip() if len(lines) > 0 else ""
t = lines[1].strip() if len(lines) > 1 else ""
prev = list(range(len(t) + 1))
for i in range(1, len(s) + 1):
    cur = [i] + [0] * len(t)
    for j in range(1, len(t) + 1):
        if s[i - 1] == t[j - 1]:
            cur[j] = prev[j - 1]
        else:
            cur[j] = 1 + min(prev[j - 1], prev[j], cur[j - 1])
    prev = cur
print(prev[len(t)])
