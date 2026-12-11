import sys


def parse_line(line):
    """Parse an instruction into an affine operation and an optional condition.

    The operation is represented as ``acc * multiplier + added``.
    """
    _, right = line.split(" = ", 1)

    op, _, cond = right.partition(" if ")
    if "<" in cond:
        cond = cond.split(" < ")
        condition = "<", int(cond[1])
    elif ">" in cond:
        cond = cond.split(" > ")
        condition = ">", int(cond[1])
    else:
        condition = None, None

    if op[:3] == "acc":
        added = int(op.split(" + ")[1])
        operation = 1, added
    else:
        added = int(op.split(" - ")[0])
        operation = -1, added

    return operation, condition


def forward(acc, instruction):
    (multiplier, added), (test, value) = instruction
    if test == "<":
        if acc < value:
            acc = acc * multiplier + added
    elif test == ">":
        if acc > value:
            acc = acc * multiplier + added
    else:
        acc = acc * multiplier + added

    return acc


def backward(result, instruction):
    # Find all possible acc values that could have produced the result.
    # This is not used in the final version, as we switched to using ranges
    # instead of individual values.
    (multiplier, added), (test, value) = instruction
    accs = set()
    transformed = (result - added) // multiplier

    if test == "<":
        if transformed < value:
            accs.add(transformed)
        if result >= value:
            accs.add(result)
    elif test == ">":
        if transformed > value:
            accs.add(transformed)
        if result <= value:
            accs.add(result)
    else:
        accs.add(transformed)

    return accs


def backward_range(result_range, instruction):
    """Return the input ranges that can produce an inclusive result range."""
    (multiplier, added), (test, value) = instruction
    start, end = result_range
    possible_ranges = []

    # Invert the affine operation. Reflections also reverse the endpoints.
    if multiplier == 1:
        new_start = start - added
        new_end = end - added
    else:
        new_start = added - end
        new_end = added - start

    if test == "<":
        # Values below the threshold took the transformed branch.
        if new_start < value:
            possible_ranges.append((new_start, min(new_end, value - 1)))
        # Values at or above the threshold were left unchanged.
        if end >= value:
            possible_ranges.append((max(start, value), end))
    elif test == ">":
        # Values above the threshold took the transformed branch.
        if new_end > value:
            possible_ranges.append((max(new_start, value + 1), new_end))
        # Values at or below the threshold were left unchanged.
        if start <= value:
            possible_ranges.append((start, min(end, value)))
    else:
        possible_ranges.append((new_start, new_end))

    return possible_ranges


def merge_ranges(ranges):
    """Merge overlapping or adjacent inclusive ranges."""
    if not ranges:
        return []
    ranges = sorted(ranges)
    merged = [ranges[0]]
    for current in ranges[1:]:
        last = merged[-1]
        if current[0] <= last[1] + 1:
            merged[-1] = (last[0], max(last[1], current[1]))
        else:
            merged.append(current)
    return merged


# PART 1
#
instructions = [parse_line(line) for line in sys.stdin.read().splitlines()]

# Execute the program from the known initial value.
acc = 2026
for instruction in instructions:
    acc = forward(acc, instruction)
print(acc)


# PART 2
#
# Work backward from the desired result, keeping compact ranges
# instead of every possible accumulator value.
result_ranges = [(2026, 2026)]
for instruction in reversed(instructions):
    new_ranges = []
    for result_range in result_ranges:
        new_ranges.extend(backward_range(result_range, instruction))
    result_ranges = merge_ranges(new_ranges)

# Ranges are inclusive, so each contains end - start + 1 values.
print(sum(end - start + 1 for start, end in result_ranges))
