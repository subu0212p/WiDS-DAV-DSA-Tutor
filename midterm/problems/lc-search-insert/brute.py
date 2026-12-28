import json
nums = json.loads(input())
t = json.loads(input())
print(sum(1 for x in nums if x < t))
