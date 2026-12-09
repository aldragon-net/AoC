TEST = False
filename = 'test-2026-09.txt' if TEST else 'input-2026-09.txt'
with open(filename, 'r') as f:
    lines = f.readlines()

PRINT_COST ={
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
    '.': 0,
    '#': 0
}

size = len(lines)
field = [['#' for _ in range(size+2)] for _ in range(size+2)]

for x in range(size):
    for y in range(size):
        field[x+1][y+1] = lines[y][x]


def print_field():
    for y in range(size+2):
        for x in range(size+2):
            print(field[x][y], end='')
        print()


def up_possible(x, y):
    if field[x][y-1] in ['.', '|', '7', 'F']:
        return 1
    return 0


def down_possible(x, y):
    if field[x][y+1] in ['.', '|', 'J', 'L']:
        return 1
    return 0


def left_possible(x, y):
    if field[x-1][y] in ['.', '-', 'F', 'L']:
        return 1
    return 0


def right_possible(x, y):
    if field[x+1][y] in ['.', '-', 'J', '7']:
        return 1
    return 0


def up_exist(x, y):
    if field[x][y-1] in ['|', '7', 'F']:
        return 1
    return 0


def down_exist(x, y):
    if field[x][y+1] in ['|', 'J', 'L']:
        return 1
    return 0


def left_exist(x, y):
    if field[x-1][y] in ['-', 'F', 'L']:
        return 1
    return 0


def right_exist(x, y):
    if field[x+1][y] in ['-', 'J', '7']:
        return 1
    return 0


def decision(x, y):
    if field[x][y] != '.':
        return None
    up = up_possible(x, y)
    down = down_possible(x, y)
    left = left_possible(x, y)
    right = right_possible(x, y)
    if sum((up, down, left, right)) == 2:
        if up and down:
            return '|'
        if left and right:
            return '-'
        if up and right:
            return 'L'
        if up and left:
            return 'J'
        if down and right:
            return 'F'
        if down and left:
            return '7'
    up = up_exist(x, y)
    down = down_exist(x, y)
    left = left_exist(x, y)
    right = right_exist(x, y)
    if up and down:
        return '|'
    if left and right:
        return '-'
    if up and right:
        return 'L'
    if up and left:
        return 'J'
    if down and right:
        return 'F'
    if down and left:
        return '7'


def calculate_print_cost():
    cost = 0
    for x in range(size):
        for y in range(size):
            trace = field[x+1][y+1]
            cost += PRINT_COST[trace]*(1 + y + 1000*x)
    return cost


while True:
    fixes = 0
    for y in range(1, size+1):
        for x in range(1, size+1):
            fix = decision(x, y)
            if fix:
                field[x][y] = fix
                fixes += 1
    if fixes == 0:
        break

print('Cost part 1:', calculate_print_cost())

print_field()
# part 2
x, y = 1, 1
last_dir = 'down'  # запуск обхода с верхнего угла направо
while True:
    up = up_exist(x, y)
    down = down_exist(x, y)
    left = left_exist(x, y)
    right = right_exist(x, y)
    if up and last_dir != 'up':
        x, y = x, y - 1
        last_dir = 'down'
        continue
    if down and last_dir != 'down':
        x, y = x, y + 1
        last_dir = 'up'
        continue
    if right and last_dir != 'right':
        x, y = x + 1, y
        last_dir = 'left'
        continue
    if left and last_dir != 'left':
        x, y = x -1, y
        last_dir = 'right'
        continue
    print('Тупик на', x, y)
    break
    # TODO: угадайка
    if (x, y) == (1, 1):
        break
