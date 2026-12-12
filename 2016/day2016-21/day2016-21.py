from itertools import permutations

TEST = False

password = 'abcde' if TEST else 'abcdefgh'
filename = 'test-2016-21.txt' if TEST else 'input-2016-21.txt'
with open(filename, 'r') as f:
    lines = f.readlines()

password = [c for c in password]


def execute_command(password, command):
    scrambled = [i for i in password]
    words = command.strip().split()

    if words[0] == 'swap':
        if words[1] == 'position':
            x, y = int(words[2]), int(words[5])
            scrambled[x], scrambled[y] = scrambled[y], scrambled[x]
        if words[1] == 'letter':
            let_1, let_2 = words[2], words[5]
            x, y = scrambled.index(let_1), scrambled.index(let_2)
            scrambled[x], scrambled[y] = scrambled[y], scrambled[x]

    if words[0] == 'move':
        x, y = int(words[2]), int(words[5])
        letter = scrambled.pop(x)
        scrambled.insert(y, letter)

    if words[0] == 'rotate':
        if words[1] == 'based':
            letter = words[6]
            position = scrambled.index(letter)
            rotations = (1 + position) if position < 4 else (1 + position) + 1
            for i in range(rotations):
                scrambled.insert(0, (scrambled.pop()))
        else:
            if words[1] == 'right':
                steps = int(words[2])
                for i in range(steps):
                    scrambled.insert(0, (scrambled.pop()))
            if words[1] == 'left':
                steps = int(words[2])
                for i in range(steps):
                    scrambled.append(scrambled.pop(0))

    if words[0] == 'reverse':
        start, end = int(words[2]), int(words[4])
        scrambled = password[:start]
        if start > 0:
            scrambled.extend(password[end:start-1:-1])
        else:
            scrambled.extend(password[end::-1])
        scrambled.extend(password[end+1:])
    return scrambled


def scramble_password(password):
    for line in lines:
        password = execute_command(password, line)
    return ''.join(password)


print('part 1:', scramble_password(password))

for password in permutations(password):
    if scramble_password(password) == 'fbgdceah':
        print('part 2:', ''.join(password))
        break
