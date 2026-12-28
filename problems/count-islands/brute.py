import sys
data = sys.stdin.read().split()
r, c = int(data[0]), int(data[1])
g = data[2:2 + r]
# Give every land cell its own label, then let neighbours copy the smaller label until
# nothing changes. Slow, but obviously right.
label = {(i, j): i * c + j for i in range(r) for j in range(c) if g[i][j] == "1"}
changed = True
while changed:
    changed = False
    for (i, j) in label:
        for nb in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if nb in label and label[nb] < label[(i, j)]:
                label[(i, j)] = label[nb]
                changed = True
print(len(set(label.values())))
