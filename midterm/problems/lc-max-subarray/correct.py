import json
nums = json.loads(input())
best, cur = nums[0], 0
for x in nums:
    cur = max(x, cur + x)
    best = max(best, cur)
print(best)
