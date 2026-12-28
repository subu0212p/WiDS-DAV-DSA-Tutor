import json
s = json.loads(input())
prev = None
while prev != s:
    prev = s
    s = s.replace("()", "").replace("[]", "").replace("{}", "")
print("true" if s == "" else "false")
