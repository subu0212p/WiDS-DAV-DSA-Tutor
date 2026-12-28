from collections import deque
n, s = map(int, input().split())
coins = list(map(int, input().split()))
# Breadth-first search over amounts: the first time we reach s is the fewest coins.
dist = {0: 0}
q = deque([0])
while q:
    v = q.popleft()
    for c in coins:
        if v + c <= s and v + c not in dist:
            dist[v + c] = dist[v] + 1
            q.append(v + c)
print(dist.get(s, -1))
