n, x = map(int, input().split())
a = list(map(int, input().split()))
lo, hi = 0, n          # answer is in [lo, hi]; hi = n means "not found"
while lo < hi:
    mid = (lo + hi) // 2
    if a[mid] < x:
        lo = mid + 1
    else:
        hi = mid
print(lo if lo < n and a[lo] == x else -1)
