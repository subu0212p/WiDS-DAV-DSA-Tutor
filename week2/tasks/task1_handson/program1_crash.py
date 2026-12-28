# Student's doubt: "Next greater element. Works on the sample, crashes on my own test. Why?"
# Input: n, then n numbers. Output: for each number, the next bigger number to its right, or -1.
n = int(input())
a = list(map(int, input().split()))
ans = [-1] * n
stack = []
for i in range(n):
    while a[stack[-1]] < a[i]:
        ans[stack.pop()] = a[i]
    stack.append(i)
print(*ans)
