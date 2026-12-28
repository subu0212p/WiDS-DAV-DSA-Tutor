# Adds up all the numbers: one loop over n numbers.
n = int(input())
a = list(map(int, input().split()))
total = 0
for x in a:
    total += x
print(total)
