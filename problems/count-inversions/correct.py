import sys
sys.setrecursionlimit(10000)


def sort_count(a):
    if len(a) <= 1:
        return a, 0
    mid = len(a) // 2
    left, x = sort_count(a[:mid])
    right, y = sort_count(a[mid:])
    merged, inv, i, j = [], x + y, 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            inv += len(left) - i     # right[j] is smaller than everything left in `left`
            j += 1
    merged += left[i:] + right[j:]
    return merged, inv


n = int(input())
a = list(map(int, input().split()))
print(sort_count(a)[1])
