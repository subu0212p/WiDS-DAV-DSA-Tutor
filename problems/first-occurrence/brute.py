n, x = map(int, input().split())
a = list(map(int, input().split()))
print(a.index(x) if x in a else -1)
