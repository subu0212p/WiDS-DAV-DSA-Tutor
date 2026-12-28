n, s = map(int, input().split())
coins = list(map(int, input().split()))
INF = float("inf")
dp = [0] + [INF] * s          # dp[v] = fewest coins that make v
for v in range(1, s + 1):
    for c in coins:
        if c <= v and dp[v - c] + 1 < dp[v]:
            dp[v] = dp[v - c] + 1
print(dp[s] if dp[s] != INF else -1)
