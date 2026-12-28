import sys
data = sys.stdin.read().split()
n, W = int(data[0]), int(data[1])
dp = [0] * (W + 1)       # dp[c] = best value with capacity c, using the items seen so far
for i in range(n):
    w, v = int(data[2 + 2 * i]), int(data[3 + 2 * i])
    for c in range(W, w - 1, -1):     # go DOWN so each item is used at most once
        dp[c] = max(dp[c], dp[c - w] + v)
print(dp[W])
