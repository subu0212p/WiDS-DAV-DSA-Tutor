import sys
data = sys.stdin.read().split()
n, W = int(data[0]), int(data[1])
items = [(int(data[2 + 2 * i]), int(data[3 + 2 * i])) for i in range(n)]
best = 0
for mask in range(1 << n):             # try every subset
    w = sum(items[i][0] for i in range(n) if mask >> i & 1)
    v = sum(items[i][1] for i in range(n) if mask >> i & 1)
    if w <= W:
        best = max(best, v)
print(best)
