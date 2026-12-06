TEST = False
filename = 'test-2026-06.txt' if TEST else 'input-2026-06.txt'
with open(filename, 'r') as f:
    lines = f.readlines()

nodes = {}
for line in lines:
    node = int(line.strip().split('-')[0])
    connections = [int(n) for n in line.strip().split('-')[1].split(',')]
    if node not in nodes:
        nodes[node] = set(connections)
    else:
        for c in connections:
            nodes[node].add(c)
    for c in connections:
        if c not in nodes:
            nodes[c] = set([node])
        else:
            nodes[c].add(node)

corners = []
for node, connections in nodes.items():
    if len(connections) == 2:
        corners.append(node)
print('Corners:', corners)


def distances_from(node):
    distances = {node: 0}
    current = set([node])
    while current:
        node = current.pop()
        cur_dist = distances[node]
        connections = nodes[node]
        for c in connections:
            if c not in distances or distances[c] > cur_dist + 1:
                distances[c] = cur_dist + 1
                current.add(c)
    return distances


# part 1
candidates = {}

for corner in corners:
    distances = distances_from(corner)
    if not candidates:
        candidates = distances
    else:
        rest = {}
        for c in candidates:
            if distances[c] == candidates[c]:
                rest[c] = distances[c]
        candidates = rest

print('part 1', candidates)


def distance_between(node_1, node_2):
    return distances_from(node_1)[node_2]


def possible_from(x, y, dist):
    possible = []
    for i in range(dist+1):
        dx = dist - i
        dy = dist - dx
        possible.append((x+dx, y+dy))
        possible.append((x+dx, y-dy))
        possible.append((x-dx, y+dy))
        possible.append((x-dx, y-dy))
    return set(possible)


def possible_from_3_refs(node):
    # R1: 47,30
    x1, y1 = 47, 30
    ref_1 = 1
    # R2: 29, 59
    x2, y2 = 29, 59
    ref_2 = 2
    # R3:56,35
    ref_3 = 3
    x3, y3 = 56, 35
    p1 = possible_from(x1, y1, distance_between(ref_1, node))
    p2 = possible_from(x2, y2, distance_between(ref_2, node))
    p3 = possible_from(x3, y3, distance_between(ref_3, node))
    return p1 & p2 & p3


corners_possible_positions = {}
for corner in corners:
    corners_possible_positions[corner] = possible_from_3_refs(corner)

for x_c1224, y_c1224 in corners_possible_positions[1224]:
    for x_c4, y_c4 in corners_possible_positions[4]:
        for x_c772, y_c772 in corners_possible_positions[772]:
            for x_c597, y_c597 in corners_possible_positions[597]:
                if (x_c597 == x_c1224 + 40 and y_c597 == y_c1224 + 40
                        and x_c4 == x_c1224 and y_c4 == y_c1224 + 40
                        and x_c772 == x_c1224 + 40 and y_c772 == y_c1224):
                    corners_positions = {
                        4: (x_c4, y_c4),
                        597: (x_c597, y_c597),
                        772: (x_c772, y_c772),
                        1224: (x_c1224, y_c1224)
                    }


def possible_from_4_corners(corners_positions, node):
    p = set()
    for corner, coords in corners_positions.items():
        x, y = coords
        if not p:
            p = possible_from(x, y, distance_between(corner, node))
        else:
            p = p & possible_from(x, y, distance_between(corner, node))
    return p


print('part 2', possible_from_4_corners(corners_positions, 2026))
