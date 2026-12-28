import json
a = json.loads(input())
print(max(sum(a[i:j + 1]) for i in range(len(a)) for j in range(i, len(a))))
