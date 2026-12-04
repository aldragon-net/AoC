TEST = False
filename = 'test-2026-04.txt' if TEST else 'input-2026-04.txt'
with open(filename, 'r') as f:
    lines = f.readlines()


def generate_instructions(code, n):
    instruction = ['?' for i in range(n)]
    i = 0
    while i * n <= len(code) - 1:
        for j in range(n):
            if i*n + j >= len(code):
                return instruction
            if code[i * n + j] == '?':
                continue
            if instruction[j] == '?':
                instruction[j] = code[i * n + j]
            elif instruction[j] != code[i * n + j]:
                return None
        i += 1
    return instruction


def find_min_instruction(code):
    for n in range(1, len(code)+1):
        instruction = generate_instructions(code, n)
        if instruction is not None:
            return instruction
    return None


total = 0
for line in lines:
    code = line.strip()
    instruction = find_min_instruction(code)
    total += len(instruction) if instruction else 0

print(total)

stripped = [line.strip() for line in lines]
giant_code = ''.join(stripped)
instruction = find_min_instruction(giant_code)
print(len(instruction))
