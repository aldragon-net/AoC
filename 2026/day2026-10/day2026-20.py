TEST = False
filename = 'test-2026-10.txt' if TEST else 'input-2026-10.txt'


def read_fields(filename):
    """Read a txt file of game fields separated by blank lines.

    Returns a list of fields, each field is a two-dimensional list field[x][y]
    of characters ('#', '.', 'S', '@').
    """
    fields = []
    current = []
    with open(filename, 'r') as f:
        for line in f:
            line = line.rstrip('\n')
            if line == '':
                if current:
                    fields.append(current)
                    current = []
            else:
                current.append(list(line))
    if current:
        fields.append(current)
    return fields


def bfs_dist(field):
    """Breadth-first search over the field paths.

    Returns (dist, exits): dist[e][x][y] is the minimal number of moves
    (up, down, left, right) from cell (x, y) to exit e (-1 if unreachable),
    exits is the list of coordinates of all 'S'. One BFS per exit.
    """
    from collections import deque
    rows = len(field)
    cols = len(field[0])
    exits = []
    for x in range(rows):
        for y in range(cols):
            if field[x][y] == 'S':
                exits.append((x, y))
    dist = []
    for ex, ey in exits:
        d = [[-1] * cols for _ in range(rows)]
        d[ex][ey] = 0
        q = deque([(ex, ey)])
        while q:
            x, y = q.popleft()
            nd = d[x][y] + 1
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < rows and 0 <= ny < cols and field[nx][ny] != '#' \
                        and d[nx][ny] == -1:
                    d[nx][ny] = nd
                    q.append((nx, ny))
        dist.append(d)
    return dist, exits


def _min_cost_assignment(cost):
    """Minimum total cost one-to-one assignment (rectangular cost matrix)."""
    from collections import deque
    INF = float('inf')
    n = len(cost)
    m = len(cost[0])
    u = [0] * (n + 1)   # robots + dummy
    v = [0] * (m + 1)   # exits
    p = [0] * (m + 1)   # p[j] = row assigned to exit j
    way = [0] * (m + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [INF] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = INF
            j1 = -1
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    total = 0
    for j in range(1, m + 1):
        if p[j] <= n:
            total += cost[p[j] - 1][j - 1]
    return total


def solve(field):
    """Minimum total number of moves to bring all robots '@' to exits 'S'.

    Each exit receives at most one robot. Robots may pass over each other
    and over exit cells. Returns -1 if some robot cannot reach an exit.
    """
    dist, exits = bfs_dist(field)
    robots = [(x, y) for x in range(len(field))
              for y in range(len(field[0])) if field[x][y] == '@']
    k = len(robots)
    if k > len(exits):
        return -1
    INF = float('inf')
    cost = []
    for rx, ry in robots:
        row = []
        for e in range(len(exits)):
            d = dist[e][rx][ry]
            row.append(d if d >= 0 else INF)
        cost.append(row)
    if any(all(c == INF for c in row) for row in cost):
        # some robot cannot reach any exit at all
        return -1
    if k <= 8:
        from itertools import permutations
        best = INF
        for perm in permutations(range(len(exits)), k):
            total = sum(cost[i][perm[i]] for i in range(k))
            if total < best:
                best = total
        return best
    return _min_cost_assignment(cost)


def _shift_positions(field, positions, dirs):
    """Simulate one simultaneous move of all robots.

    positions: iterable of (x, y), duplicates allowed (two robots may
    share a cell). dirs: list of (dx, dy). A robot stays put if the
    neighbouring cell in that direction is a wall or outside.
    Returns a sorted tuple of new positions (duplicates preserved).
    """
    rows = len(field)
    cols = len(field[0])
    result = []
    for x, y in positions:
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if 0 <= nx < rows and 0 <= ny < cols and field[nx][ny] != '#':
                result.append((nx, ny))
                break
        else:
            result.append((x, y))
    return tuple(sorted(result))


def _assignment_bounds(dist, exits, positions, k):
    """Admissible lower bound on remaining moves for a position tuple.

    Robots move simultaneously in the same direction, so for any two
    robots the difference of their x coordinates (and of their y
    coordinates) changes by at most 1 per move. For a one-robot-per-exit
    assignment the number of remaining moves is therefore at least

        max( max_i dist(robot_i, exit_i),
             max_pairs max(|dx_cur - dx_exit|, |dy_cur - dy_exit|) )

    where dx_cur, dy_cur are the coordinate differences between the two
    robots and dx_exit, dy_exit between their assigned exits. We return
    the minimum of this bound over all assignments.
    """
    from itertools import permutations
    INF = float('inf')
    n = len(exits)

    def bound_for(perm):
        b = 0
        for i in range(k):
            x, y = positions[i]
            d = dist[perm[i]][x][y]
            if d < 0:
                return INF
            if d > b:
                b = d
        for i in range(k):
            xi, yi = positions[i]
            xa, ya = exits[perm[i]]
            for j in range(i + 1, k):
                xj, yj = positions[j]
                xb, yb = exits[perm[j]]
                vx = (xi - xj) - (xa - xb)
                if vx < 0:
                    vx = -vx
                if vx > b:
                    b = vx
                vy = (yi - yj) - (ya - yb)
                if vy < 0:
                    vy = -vy
                if vy > b:
                    b = vy
        return b

    if k <= 8:
        best = INF
        for perm in permutations(range(n), k):
            b = bound_for(perm)
            if b < best:
                best = b
        return best

    # k > 8: too many assignments; use the weakest admissible bound,
    # the largest nearest-exit distance of a robot.
    best = 0
    for x, y in positions:
        dmin = INF
        for e in range(n):
            d = dist[e][x][y]
            if d >= 0 and d < dmin:
                dmin = d
        if dmin == INF:
            return INF
        if dmin > best:
            best = dmin
    return best


def solve_sync(field):
    """Minimum number of simultaneous moves to put all robots on exits.

    Every move moves ALL robots in one direction (up, down, left or right);
    a robot whose neighbour in that direction is a wall does not move.
    Robots are not fixed at exits and may pass over each other.
    Returns -1 if the exits cannot be occupied simultaneously.
    """
    dist, exits = bfs_dist(field)
    exit_set = frozenset(exits)
    robots = tuple(sorted((x, y) for x in range(len(field))
                          for y in range(len(field[0])) if field[x][y] == '@'))
    k = len(robots)
    if k > len(exits):
        return -1
    INF = float('inf')
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
    start = tuple(sorted(robots))

    def is_goal(pos):
        # all robots on distinct exit cells (one robot per exit)
        return len(pos) == k and len(set(pos)) == k and set(pos) <= exit_set

    if is_goal(start):
        return 0

    def h(positions):
        # admissible lower bound on the moves still needed
        return _assignment_bounds(dist, exits, positions, k)

    # A* search: states are sorted tuples of robot positions (duplicates
    # allowed, two robots may share a cell); one step is one simultaneous
    # move in one of the four directions. The heap is ordered by g + h,
    # so the first goal popped is optimal. With a weak heuristic this
    # behaves like Dijkstra/BFS but without restarts.
    import heapq
    h0 = h(start)
    if h0 == INF:
        return -1
    counter = 0
    heap = [(h0, 0, counter, start)]
    best_g = {start: 0}
    while heap:
        f, g, _, pos = heapq.heappop(heap)
        if is_goal(pos):
            return g
        if g > best_g.get(pos, INF):
            continue
        for d in dirs:
            nxt = _shift_positions(field, pos, (d,))
            ng = g + 1
            if ng < best_g.get(nxt, INF):
                best_g[nxt] = ng
                counter += 1
                heapq.heappush(heap, (ng + h(nxt), ng, counter, nxt))
    return -1


fields = read_fields(filename)

mult = 1
for field in fields:
    mult = mult * solve(field)
print(mult)

mult = 1
for field in fields:
    s = solve_sync(field)
    mult = mult * solve_sync(field)
print(mult)
