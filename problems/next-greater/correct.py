n = int(input())
a = list(map(int, input().split()))
ans = [-1] * n
stack = []          # indices still waiting for their next greater element
for i, x in enumerate(a):
    while stack and a[stack[-1]] < x:
        ans[stack.pop()] = x
    stack.append(i)
print(*ans)
