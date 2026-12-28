import json
t = json.loads(input())
ans = []
for i in range(len(t)):
    ans.append(next((j - i for j in range(i + 1, len(t)) if t[j] > t[i]), 0))
print(json.dumps(ans, separators=(",", ":")))
