import numpy as np
from scipy.linalg import pinv, null_space

TEST = False
filename = 'test-2026-07.txt' if TEST else 'input-2026-07.txt'
with open(filename, 'r') as f:
    lines = f.readlines()

positions = {}   # absolute anchors from 'X is at x,y'
equations = []   # relative constraints, normalised below
nodes = []
node_index = {}


def idx(node):
    if node not in node_index:
        node_index[node] = len(nodes)
        nodes.append(node)
    return node_index[node]


for line in lines:
    line = line.strip()
    if not line:
        continue
    ops = line.split()
    if ops[2] == 'at':
        node = ops[0]
        x, y = ops[3].split(',')
        positions[node] = (int(x), int(y))
        idx(node)
    elif ops[3] == 'from':
        # 'A is dx,dy from B'  ->  pos(A) - pos(B) = (dx, dy)
        dx, dy = ops[2].split(',')
        equations.append(('from', ops[0], ops[4], int(dx), int(dy)))
        idx(ops[0])
        idx(ops[4])
    elif ops[2] == 'between':
        # 'M is between A and B'  ->  2*pos(M) = pos(A) + pos(B)
        equations.append(('between', ops[0], ops[3], ops[5]))
        idx(ops[0])
        idx(ops[3])
        idx(ops[5])
    elif ops[2] == 'across':
        # 'X is across M from P'  ->  pos(X) = 2*pos(M) - pos(P)
        equations.append(('across', ops[0], ops[3], ops[5]))
        idx(ops[0])
        idx(ops[3])
        idx(ops[5])

N = len(nodes)

# Build the coefficient matrix and right-hand side for each coordinate.
# Each row is (list_of_(node, coeff), rhs_x, rhs_y). The matrix is identical
# for x and y; only the RHS differs.
rows = []
for eq in equations:
    if eq[0] == 'from':
        # 'A is dx,dy from B'  ->  pos(A) - pos(B) = (dx, dy)
        _, a, b, dx, dy = eq
        rows.append([((a, 1), (b, -1)), dx, dy])
    elif eq[0] == 'between':
        # 'M is between A and B'  ->  2*pos(M) = pos(A) + pos(B)
        _, m, a, b = eq
        rows.append([((m, 2), (a, -1), (b, -1)), 0, 0])
    elif eq[0] == 'across':
        # 'X is across M from P'  ->  pos(X) = 2*pos(M) - pos(P)
        _, x, m, p = eq
        rows.append([((x, 1), (m, -2), (p, 1)), 0, 0])

A = np.zeros((len(rows), N))
bx = np.zeros(len(rows))
by = np.zeros(len(rows))

for r, (terms, rx, ry) in enumerate(rows):
    for node, coeff in terms:
        A[r, node_index[node]] = coeff
    bx[r] = rx
    by[r] = ry

# anchor rows: fix every 'at' node
for node, (x, y) in positions.items():
    r = len(A)
    A = np.vstack([A, np.zeros((1, N))])
    bx = np.append(bx, x)
    by = np.append(by, y)
    A[r, node_index[node]] = 1

# Solve each coordinate. pinv gives the minimum-norm particular solution;
# for a variable whose value is the same in every solution (i.e. not in the
# null space) that value is the unique, deducable one.
sol_x = pinv(A) @ bx
sol_y = pinv(A) @ by

# A node is deducable iff its column has no null-space component.
ns = null_space(A)
determined = np.all(np.isclose(ns, 0), axis=1)

positions = {}
for i, node in enumerate(nodes):
    if determined[i]:
        positions[node] = (round(sol_x[i]), round(sol_y[i]))

print(len(positions), 'positions found')
print('SHOVEL', positions.get('SHOVEL'))
print('X', positions.get('X'))
print('undiscovered:', sorted(n for n in nodes if n not in positions))