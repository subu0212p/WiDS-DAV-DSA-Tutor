from itertools import combinations
n = int(input())
a = list(map(int, input().split()))
best = 0
for size in range(1, n + 1):
    for idx in combinations(range(n), size):
        if all(a[idx[t]] < a[idx[t + 1]] for t in range(size - 1)):
            best = size
            break
print(best)
