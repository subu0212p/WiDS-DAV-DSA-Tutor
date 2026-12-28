import sys
data = sys.stdin.read().split()
n, m = int(data[0]), int(data[1])
edges = [(int(data[2 + 3 * i]), int(data[3 + 3 * i]), int(data[4 + 3 * i])) for i in range(m)]
INF = float("inf")
dist = [INF] * (n + 1)
dist[1] = 0
for _ in range(n):              # Bellman-Ford: relax every edge n times
    for u, v, w in edges:
        if dist[u] + w < dist[v]:
            dist[v] = dist[u] + w
        if dist[v] + w < dist[u]:
            dist[u] = dist[v] + w
print(dist[n] if dist[n] != INF else -1)
