import math

TEST = False
filename = 'test-2026-08.txt' if TEST else 'input-2026-08.txt'
with open(filename, 'r') as f:
    lines = f.readlines()

seed = lines[0].strip().split(':')[1].strip()
start = int(lines[1].strip().split(':')[1].strip())
length = int(lines[2].strip().split(':')[1].strip())

ADD_TO_START = 100000000000000

# part 1 naive
#
# seed = [c for c in seed]
# i = 0
# while len(seed) < start + length:
#     i += 1
#     appendix = [c for c in seed[i-1:2*i-1]]
#     appendix_reversed = appendix[::-1]
#     seed.extend(appendix_reversed)
# password = ''.join(seed[start-1:start+length-1])
# print('part 1 password:', password)

L = len(seed)


def length_at_step(n):
    return L + n*(n+1)//2


def step_writing_position(i):
    m = i - L
    if m <= 0:
        return 0
    n = (math.isqrt(1 + 8 * m) - 1) // 2
    if n * (n + 1) // 2 < m:
        n += 1
    return n


def define_symbol(i):                   # numeration from 1
    n = step_writing_position(i)
    if n == 0:
        return seed[i-1]
    position_in_chunk = i - length_at_step(n-1)               # from 1
    position_in_unreversed_chunk = n + 1 - position_in_chunk  # from 1
    position_in_string = n + position_in_unreversed_chunk - 1
    return define_symbol(position_in_string)


def generate_password(start, length):
    password = ''
    for i in range(start, start+length):
        password += define_symbol(i)
    return password


print('part 1:', generate_password(start, length))
print('part 2:', generate_password(start+ADD_TO_START, length))
