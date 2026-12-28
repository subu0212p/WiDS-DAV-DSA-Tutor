n = int(input())
a = list(map(int, input().split()))
ans = []
for i in range(n):
    nxt = -1
    for j in range(i + 1, n):
        if a[j] > a[i]:
            nxt = a[j]
            break
    ans.append(nxt)
print(*ans)
