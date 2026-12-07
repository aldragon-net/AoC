TEST = False
filename = 'test-2026-07.txt' if TEST else 'input-2026-07.txt'
with open(filename, 'r') as f:
    lines = f.readlines()

instructions = {}
for line in lines:
    node = line.strip().split()[0]
    if node in instructions:
        print(node, instructions[node], line.strip().split()[2:])
    instructions[node] = line.strip().split()[2:]

positions = {}

def read_instruction(node):
    if node in positions:
        return positions[node]
    if node in instructions:
        instruction = instructions[node]
        if instruction[0] == 'at':
            x, y = instruction[1].split(',')[0], instruction[1].split(',')[1] 
            x, y = int(x), int(y)
        elif instruction[0] == 'between':
            node_1, node_2 = instruction[1], instruction[3]
            x1, y1 = read_instruction(node_1)
            x2, y2 = read_instruction(node_2)
            x = int((x1 + x2)/2)
            y = int((y1 + y2)/2)
        elif instruction[1] == "from":
            ref_node = instruction[2]
            ref_x, ref_y = read_instruction(ref_node)
            dx, dy = instruction[0].split(',')
            dx, dy = int(dx), int(dy)
            x, y = ref_x + dx, ref_y + dy
        else:
            print('OOOOPS!', node)
    else:
        for n, instruction in instructions.items():
            if node in instruction:
                break
        if instruction[0] == 'between':
            i = 1 if node == instruction[3] else 3
            close_x, close_y = read_instruction(n)
            far_x, far_y = read_instruction(instruction[i])
            dx, dy = far_x - close_x, far_y - close_y
            x, y = close_x - dx, close_y - dy
        else:
            print(node, instruction)
    positions[node] = (x, y)
    return (x, y)

# print(read_instruction('SHOVEL'))

# print(read_instruction('X'))