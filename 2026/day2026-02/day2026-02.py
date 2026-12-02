from collections import Counter

TEST = False
filename = 'test-2026-02.txt' if TEST else 'input-2026-02.txt'
with open(filename, 'r') as f:
    lines = f.readlines()
program = lines[0].strip()

colors = {
    'r': 0,
    'o': 1,
    'y': 2,
    'g': 3,
    'b': 4,
    'v': 5
    }

pos = 0
for c in program:
    cur_mod = pos % 6
    next = colors[c]
    shift = (next - cur_mod) % 6 or 6
    pos += shift

print(pos)

counts = Counter(program)

moves = (counts['r'] * 6            # если все буквы присутствуют хотя бы по разу
         + (counts['v']-1) * 6 + 5
         + (counts['b']-1) * 6 + 5
         + (counts['g']-1) * 6 + 5
         + (counts['y']-1) * 6 + 5
         + (counts['o']-1) * 6 + 5)

print(moves)
