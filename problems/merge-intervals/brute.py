import sys
data = sys.stdin.read().split()
n = int(data[0])
iv = [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]
# Mark every point that is covered, using doubled coordinates so that [1,2] and [3,4]
# stay apart (2*2=4 and 2*3=6 leave 5 uncovered) but [1,3] and [3,5] join at 6.
covered = set()
for l, r in iv:
    covered.update(range(2 * l, 2 * r + 1))
pts = sorted(covered)
out = []
start = prev = pts[0]
for p in pts[1:]:
    if p != prev + 1:
        out.append((start // 2, prev // 2))
        start = p
    prev = p
out.append((start // 2, prev // 2))
print(len(out))
for l, r in out:
    print(l, r)
