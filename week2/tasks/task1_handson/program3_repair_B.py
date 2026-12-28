# Student's doubt: "Maximum sum of any k consecutive numbers. It won't even run."
# Input: n k, then n numbers. Output: the largest sum of k numbers in a row.
n, k = map(int, input().split())
a = list(map(int, input().split()))
window = sum(a[:k])
best = window
for i in range(k, n):
    window += a[i] - a[i - k]
    best = max(best, window)
print(best)
