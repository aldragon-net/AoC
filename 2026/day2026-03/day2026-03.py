TEST = False
filename = 'test-2026-03.txt' if TEST else 'input-2026-03.txt'
with open(filename, 'r') as f:
    lines = f.readlines()

field = [[c for c in line.strip()] for line in lines]
size = len(field)

squares_count = 0
for y in range(size):
    for x in range(size):
        if field[y][x] == '#':
            for d in range(1, min(size - x, size - y)):
                if all((field[y + d][x + d] == '#',
                       field[y + d][x] == '#',
                       field[y][x + d] == '#')):
                    squares_count += 1
print(squares_count)

squares = set()
for y in range(size):
    for x in range(size):
        if field[y][x] == '#':
            for dx in range(size-x):
                for dy in range(size-y):
                    if dx == 0 and dy == 0:
                        continue
                    if all((0 <= x + dx + dy < size,
                            0 <= y + dy < size,
                            0 <= y - dx < size)):
                        if all((field[y + dy][x + dx] == '#',
                                field[y + dy - dx][x + dx + dy] == '#',
                                field[y - dx][x + dy] == '#'
                                )):
                            squares.add(tuple(sorted([
                                (x, y), (x + dx, y + dy),
                                (x + dx + dy, y + dy - dx), (x + dy, y - dx)
                                ])))
print(len(squares))
