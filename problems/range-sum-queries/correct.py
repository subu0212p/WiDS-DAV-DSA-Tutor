import sys
data = sys.stdin.read().split()
n, q = int(data[0]), int(data[1])
a = data[2:2 + n]
pre = [0] * (n + 1)          # pre[i] = a[1] + ... + a[i]
for i in range(n):
    pre[i + 1] = pre[i] + int(a[i])
out = []
pos = 2 + n
for _ in range(q):
    l, r = int(data[pos]), int(data[pos + 1])
    pos += 2
    out.append(pre[r] - pre[l - 1])
print("\n".join(map(str, out)))
