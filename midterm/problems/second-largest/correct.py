n = int(input())
a = set(map(int, input().split()))
print(sorted(a)[-2] if len(a) >= 2 else -1)
