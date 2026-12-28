import json, bisect
nums = json.loads(input())
t = json.loads(input())
print(bisect.bisect_left(nums, t))
