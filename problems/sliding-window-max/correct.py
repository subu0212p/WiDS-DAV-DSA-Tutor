from collections import deque
n, k = map(int, input().split())
a = list(map(int, input().split()))
dq = deque()   # indices; their values are decreasing from front to back
out = []
for i, x in enumerate(a):
    while dq and a[dq[-1]] <= x:
        dq.pop()
    dq.append(i)
    if dq[0] <= i - k:
        dq.popleft()
    if i >= k - 1:
        out.append(a[dq[0]])
print(*out)
