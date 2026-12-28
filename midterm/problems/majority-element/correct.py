from collections import Counter
n = int(input())
a = list(map(int, input().split()))
v, c = Counter(a).most_common(1)[0]
print(v if 2 * c > n else -1)
