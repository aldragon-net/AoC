TEST = False

filename = 'test-2016-22.txt' if TEST else 'input-2016-22.txt'
with open(filename, 'r') as f:
    lines = f.readlines()

nodes = []

for i in range(2, len(lines)):
    line = lines[i]
    address, size, used, avail, _ = line.strip().split()
    size = int(size.strip('T'))
    used = int(used.strip('T'))
    avail = int(avail.strip('T'))
    address = address.split('-')
    x, y = int(address[1].strip('x')), int(address[2].strip('y'))
    nodes.append(((x, y), size, used, avail))

print(nodes[0], nodes[-1])

pairs = []
for i in range(len(nodes)):
    for j in range(len(nodes)):
        if j == i:
            continue
        _, _, used_a, _ = nodes[i]
        _, _, _, avail_b = nodes[j]
        if used_a > 0 and used_a <= avail_b:
            pairs.append((i, j))

print(len(pairs))

adjacent_pairs = []
for pair in pairs:
    node_1, node_2 = nodes[pair[0]], nodes[pair[1]]
    coords_1, _, _, _ = node_1
    coords_2, _, _, _ = node_2
    x1, y1 = coords_1
    x2, y2 = coords_2
    if (x1 == x2 and abs(y2-y1) == 1) or (y1 == y2 and abs(x2-x1) == 1):
        adjacent_pairs.append(pair)

print(len(adjacent_pairs))

