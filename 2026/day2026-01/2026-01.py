TEST = False
filename = 'test-2026-01.txt' if TEST else 'input-2026-01.txt'
with open(filename, 'r') as f:
    lines = f.readlines()


numbers = {}
for line in lines:
    n = int(line.strip())
    if n not in numbers:
        numbers[n] = 1
    else:
        numbers[n] += 1

numbers = [(n, numbers[n]) for n in numbers]

numbers.sort(key=lambda x: x[1], reverse=True)

print(numbers[0][0]*numbers[1][0]*numbers[2][0])
print(numbers[-1][0]*numbers[-2][0]*numbers[-3][0])
