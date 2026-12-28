# Sorts the numbers and prints the middle one: one call to sorted().
n = int(input())
a = list(map(int, input().split()))
a = sorted(a)
print(a[n // 2])
