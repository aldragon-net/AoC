from itertools import product
from functools import partial


def rappend(x, a):
    r = str(x) + str(a)
    return int(r) if len(r) <= 4 else x


def multiply(x, a):
    r = x * a
    return int(r) if len(str(r)) <= 4 else x


def divide(x, a):
    return x // a


def replace(x, a, b):
    s = str(x)
    x = int(s.replace(str(a), str(b)))
    return x


def oct(x):
    r = f'{x:o}'
    return int(r) if len(r) <= 4 else x


def bksp(x):
    if x == 0:
        return 0
    s = str(x)
    if len(s) == 1:
        return 0
    return int(s[:-1])


# TEST: [9] [*9] [/2] [1->9] [oct] [bksp]
buttons = [
    partial(rappend, a=9),
    partial(multiply, a=9),
    partial(divide, a=2),
    partial(replace, a=1, b=9),
    oct,
    bksp
]

# PROD: [/3] [1->9] [oct] [*5] [2] [0->9] [3] [bksp] [*9]
buttons = [
    partial(divide, a=3),
    partial(replace, a=1, b=9),
    oct,
    partial(multiply, a=5),
    partial(rappend, a=2),
    partial(replace, a=0, b=9),
    partial(rappend, a=3),
    bksp,
    partial(multiply, a=9)
]


# part 1
results = set()
results.add(0)
combinations = (
    [[b] for b in buttons]
    + list(product(buttons, repeat=3))
    + list(product(buttons, repeat=2))
)

for combination in combinations:
    x = 0
    for button in combination:
        x = button(x)
    results.add(x)

print('part 1', sum(results))

# part 2

results = set()
results.add(0)
while True:
    new_results = set()
    for n in results:
        for button in buttons:
            x = button(n)
            if x not in results:
                new_results.add(button(n))
    if not new_results:
        break
    results = results.union(new_results)

print('part 2', sum(results))
