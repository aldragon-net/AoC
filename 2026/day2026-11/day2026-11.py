import re

TEST = False
input_filename = 'test-2026-11.txt' if TEST else 'input-2026-11.txt'
with open(input_filename, 'r') as f:
    instruction_lines = f.readlines()


# part 1
def run(instruction_lines):
    acc = 2026
    for line in instruction_lines:
        line = line.strip()
        if not line:
            continue
        assignment, _, condition = line.partition(' if ')
        if condition:
            _, cond_op, cond_val = condition.split()
            cond_val = int(cond_val)
            if (cond_op == '>' and not acc > cond_val) or (cond_op == '<' and not acc < cond_val):
                continue
        rhs_expr = assignment.split('=', 1)[1].strip()
        if ' + ' in rhs_expr:
            acc += int(rhs_expr.split(' + ')[1])
        else:
            acc = int(rhs_expr.split(' - ')[0]) - acc
    print(acc)


run(instruction_lines)

# part 2
INSTRUCTION_RE = re.compile(r'acc = (acc \+ (-?\d+)|(-?\d+) - acc)( if acc ([<>]) (-?\d+))?$')


def parse_instruction(line):
    match = INSTRUCTION_RE.match(line.strip())
    if match.group(2) is not None:
        op_kind, constant = 'add', int(match.group(2))
    else:
        op_kind, constant = 'refl', int(match.group(3))
    guard_op = match.group(5)
    guard_threshold = int(match.group(6)) if guard_op else None
    return op_kind, constant, guard_op, guard_threshold


def clip_intervals(intervals, lo, hi):
    result = []
    for start, end in intervals:
        new_start = start if lo is None else max(start, lo)
        new_end = end if hi is None else min(end, hi)
        if new_start <= new_end:
            result.append((new_start, new_end))
    return result


def merge_intervals(intervals):
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def step_backward(intervals, instruction):
    op_kind, constant, guard_op, guard_threshold = instruction
    if not guard_op:
        if op_kind == 'add':
            return merge_intervals(sorted((start - constant, end - constant) for start, end in intervals))
        return merge_intervals(sorted((constant - end, constant - start) for start, end in intervals))
    if op_kind == 'add':
        if guard_op == '>':
            fired_branch = [(start - constant, end - constant) for start, end in clip_intervals(intervals, guard_threshold + constant + 1, None)]
            identity_branch = clip_intervals(intervals, None, guard_threshold)
        else:
            fired_branch = [(start - constant, end - constant) for start, end in clip_intervals(intervals, None, guard_threshold + constant - 1)]
            identity_branch = clip_intervals(intervals, guard_threshold, None)
    else:
        if guard_op == '>':
            fired_branch = sorted((constant - end, constant - start) for start, end in clip_intervals(intervals, None, constant - guard_threshold - 1))
            identity_branch = clip_intervals(intervals, None, guard_threshold)
        else:
            fired_branch = sorted((constant - end, constant - start) for start, end in clip_intervals(intervals, constant - guard_threshold + 1, None))
            identity_branch = clip_intervals(intervals, guard_threshold, None)
    return merge_intervals(sorted(fired_branch + identity_branch))


def run_part2(instruction_lines):
    instructions = [parse_instruction(line) for line in instruction_lines if line.strip()]
    intervals = [(2026, 2026)]
    for i in range(len(instructions) - 1, -1, -1):
        intervals = step_backward(intervals, instructions[i])
        if not intervals:
            break
    print(sum(end - start + 1 for start, end in intervals))


run_part2(instruction_lines)
