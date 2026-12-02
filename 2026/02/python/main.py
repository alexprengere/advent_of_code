import sys
from collections import Counter

PATTERN = "roygbv"
# {'r': 0, 'o': 1, 'y': 2, ...
IND = {w: i for i, w in enumerate(PATTERN)}
N = len(PATTERN)


def compute_distance(program):
    i = 0
    dist = 0
    for w in program:
        i_target = IND[w]
        if i_target == i:
            dist += N
        else:
            dist += (i_target - i) % N
        i = i_target
    return dist


def optimize(program):
    # Optimizing the program can be reduced to the following: we go in the reverse
    # order of the pattern to maximize each distance, and repeat each waypoint as
    # many times as it appears in the program, for the same reason. As we start from
    # 'r', we need to make sure it is prioritized first.
    counts = Counter(program)
    order = sorted(counts, key=lambda w: -N if w == PATTERN[0] else -IND[w])
    return "".join(w * counts[w] for w in order)


for program in sys.stdin.read().splitlines():
    print(compute_distance(program))
    print(compute_distance(optimize(program)))
