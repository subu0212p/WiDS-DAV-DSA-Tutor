from bisect import bisect_left
n = int(input())
a = list(map(int, input().split()))
tails = []   # tails[L] = smallest possible last element of an increasing subsequence of length L+1
for x in a:
    i = bisect_left(tails, x)
    if i == len(tails):
        tails.append(x)
    else:
        tails[i] = x
print(len(tails))
