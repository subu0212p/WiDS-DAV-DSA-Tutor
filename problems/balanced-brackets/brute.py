import sys
s = sys.stdin.readline().strip()
while True:
    t = s.replace("()", "").replace("[]", "").replace("{}", "")
    if t == s:
        break
    s = t
print("YES" if s == "" else "NO")
