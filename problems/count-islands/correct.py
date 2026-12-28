import sys
from collections import deque
data = sys.stdin.read().split()
r, c = int(data[0]), int(data[1])
g = [list(row) for row in data[2:2 + r]]
islands = 0
for i in range(r):
    for j in range(c):
        if g[i][j] == "1":
            islands += 1
            g[i][j] = "0"
            q = deque([(i, j)])
            while q:
                x, y = q.popleft()
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < r and 0 <= ny < c and g[nx][ny] == "1":
                        g[nx][ny] = "0"
                        q.append((nx, ny))
print(islands)
