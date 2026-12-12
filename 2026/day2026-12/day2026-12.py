import re
import heapq
from collections import deque

TEST = False
input_filename = 'test-2026-12.txt' if TEST else 'input-2026-12.txt'

ROOM_RE = re.compile(r'Room "(.+)":\s*$')


class Room:
    def __init__(self, name, recursion_map, physical_map):
        self.name = name
        self.recursion_map = recursion_map  # list of row strings (letters/digits)
        self.physical_map = physical_map    # list of row strings ('.' and '#')

    @property
    def width(self):
        return len(self.physical_map[0])

    @property
    def height(self):
        return len(self.physical_map)

    def __repr__(self):
        return f'Room({self.name!r})'


def parse_rooms(filename):
    """Read a maze file and return {room_name: Room}."""
    rooms = {}
    name = None
    current = []  # rows of the grid being collected
    grids = []    # grids collected for the current room

    def finish_room():
        nonlocal current, grids
        if current:
            grids.append(current)
            current = []
        if name is not None:
            rooms[name] = Room(name, grids[0], grids[1])

    with open(filename, 'r') as f:
        for line in f.read().splitlines():
            m = ROOM_RE.match(line)
            if m:
                finish_room()
                name = m.group(1)
                grids = []
            elif line.strip():
                current.append(line)
            elif current:
                grids.append(current)
                current = []

    finish_room()
    return rooms


# direction name -> (start side, end side), going clockwise around the room
DIRECTIONS = (
    ('left-right', 'left', 'right'),
    ('up-down', 'top', 'bottom'),
    ('up-left', 'bottom', 'left'),
    ('up-right', 'left', 'top'),
    ('down-right', 'top', 'right'),
    ('down-left', 'right', 'bottom'),
)


def opening(physical_map, side):
    """Return (row, col) of the opening on the given side, or None."""
    h, w = len(physical_map), len(physical_map[0])
    if side == 'top':
        cells = [(0, x) for x in range(w)]
    elif side == 'bottom':
        cells = [(h - 1, x) for x in range(w)]
    elif side == 'left':
        cells = [(y, 0) for y in range(h)]
    else:  # 'right'
        cells = [(y, w - 1) for y in range(h)]
    for cell in cells:
        if physical_map[cell[0]][cell[1]] == '.':
            return cell
    return None


def min_crossing_moves(physical_map):
    """Minimal moves to cross the map in each of the six directions.

    A crossing goes from the opening on the start side to the opening on
    the end side (see DIRECTIONS). Movement is one step to an orthogonally
    adjacent '.' cell. Returns {direction: moves}; moves is None when the
    crossing is impassable.
    """
    h, w = len(physical_map), len(physical_map[0])
    result = {}
    for name, start_side, end_side in DIRECTIONS:
        start = opening(physical_map, start_side)
        end = opening(physical_map, end_side)
        if start is None or end is None:
            result[name] = None
            continue
        dist = {start: 0}
        queue = deque([start])
        while queue:
            y, x = queue.popleft()
            if (y, x) == end:
                break
            for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if (0 <= ny < h and 0 <= nx < w
                        and physical_map[ny][nx] == '.'
                        and (ny, nx) not in dist):
                    dist[(ny, nx)] = dist[(y, x)] + 1
                    queue.append((ny, nx))
        result[name] = dist.get(end)
    return result


SIDE_DELTAS = {'top': (-1, 0), 'bottom': (1, 0), 'left': (0, -1), 'right': (0, 1)}
OPPOSITE_SIDE = {'top': 'bottom', 'bottom': 'top', 'left': 'right', 'right': 'left'}
SIDE_PAIR_TO_DIRECTION = {
    frozenset((side_in, side_out)): name for name, side_in, side_out in DIRECTIONS
}

crossing_cache = {}  # {room_name: {level: {direction: cost or None}}}


def crossing_cost(room_name, level):
    """The six crossing costs for a room at the given recursion level.

    Level 0 is the room's physical map. A level-L room is built from the
    room's recursion map: an R x C grid whose cell (r, c) holds the room
    named by recursion_map[r][c], each instance at level L-1, placed edge
    to edge with opposing openings aligned (a seam step costs 1 move).
    Border openings other than the centered ones are sealed, so every
    level has exactly one opening per side.
    """
    per_level = crossing_cache.setdefault(room_name, {})
    if level not in per_level:
        if level == 0:
            per_level[level] = min_crossing_moves(rooms[room_name].physical_map)
        else:
            per_level[level] = _compose_crossings(room_name, level - 1)
    return per_level[level]


def _border_opening_node(side, rows, cols):
    """Node (sub-room cell, side) of the centered opening on a border side."""
    if side == 'top':
        return (0, cols // 2, 'top')
    if side == 'bottom':
        return (rows - 1, cols // 2, 'bottom')
    if side == 'left':
        return (rows // 2, 0, 'left')
    return (rows // 2, cols - 1, 'right')


def _dijkstra(adjacency, source, target):
    dist = {source: 0}
    queue = [(0, source)]
    while queue:
        d, node = heapq.heappop(queue)
        if node == target:
            return d
        if d > dist.get(node, float('inf')):
            continue
        for nxt, weight in adjacency.get(node, ()):
            nd = d + weight
            if nd < dist.get(nxt, float('inf')):
                dist[nxt] = nd
                heapq.heappush(queue, (nd, nxt))
    return dist.get(target)


def _compose_crossings(room_name, sub_level):
    """Crossing costs for a room built from sub-rooms at `sub_level`."""
    grid = rooms[room_name].recursion_map
    rows, cols = len(grid), len(grid[0])
    adjacency = {}

    def add_edge(a, b, weight):
        adjacency.setdefault(a, []).append((b, weight))
        adjacency.setdefault(b, []).append((a, weight))

    sides = tuple(SIDE_DELTAS)
    for r in range(rows):
        for c in range(cols):
            sub_costs = crossing_cost(grid[r][c], sub_level)
            for i, side_in in enumerate(sides):
                for side_out in sides[i + 1:]:
                    weight = sub_costs[SIDE_PAIR_TO_DIRECTION[
                        frozenset((side_in, side_out))]]
                    if weight is not None:
                        add_edge((r, c, side_in), (r, c, side_out), weight)
            for side, (dr, dc) in SIDE_DELTAS.items():
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    add_edge((r, c, side), (nr, nc, OPPOSITE_SIDE[side]), 1)

    result = {}
    for name, start_side, end_side in DIRECTIONS:
        source = _border_opening_node(start_side, rows, cols)
        target = _border_opening_node(end_side, rows, cols)
        result[name] = _dijkstra(adjacency, source, target)
    return result


rooms = parse_rooms(input_filename)


def final_puzzle_cost():
    """Left-right crossing cost of room 'T' at the final recursion level.

    The puzzle's "8th level of recursion" is level 9 here (level 0 is the
    physical map), i.e. a 5**10 x 5**10 cell map in the test case.
    """
    return crossing_cost('T', 9)['left-right']

if __name__ == '__main__':
    for room in rooms.values():
        print(room.name, room.width, 'x', room.height, min_crossing_moves(room.physical_map))