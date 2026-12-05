import sys
import itertools


def parse_button(button):
    if button == "bksp":
        return lambda i: i // 10
    if button == "oct":
        return lambda i: int(format(i, "o"))
    if button.startswith("*"):
        A = int(button[1:])
        return lambda i: i * A
    if button.startswith("/"):
        A = int(button[1:])
        return lambda i: i // A
    if "->" in button:
        A, B = button.split("->")
        return lambda i: int(str(i).replace(A, B))
    else:
        A = int(button)
        return lambda i: i * 10 + A


_input = sys.stdin.read().strip()

buttons = [parse_button(b[1:-1]) for b in _input.split()]


# PART 1
#
start = 0
seen = set()
for b1, b2, b3 in itertools.product(buttons, repeat=3):
    seen.add(b1(b2(b3(start))))

print(sum(seen))


# PART 2
#
todo = [0]
seen = set()
while todo:
    current = todo.pop()
    for button in buttons:
        next_value = button(current)
        if next_value > 9999:
            continue
        if next_value not in seen:
            todo.append(next_value)
            seen.add(next_value)

print(sum(seen))
