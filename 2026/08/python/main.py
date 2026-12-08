import sys
from math import isqrt


def letter_at(seed, position):
    index = position - 1

    while index >= len(seed):
        # Diagram of the appended blocks:
        #
        #       0 1  2   3          step_n
        # SEED  1 22 333 4444 ...   ????????????????????I???????
        #                           ^step_start         ^index
        #
        # We find the block containing 'index'. Block N starts after
        # N * (N + 1) / 2 appended characters, so we find the largest N for:
        # len(seed) + N * (N + 1) / 2 <= index
        # You can solve this quadratic equation for N on paper and get:
        step_n = (-1 + isqrt(1 + 8 * (index - len(seed)))) // 2
        step_start = len(seed) + step_n * (step_n + 1) // 2

        # Now that we know the block number and starting index, we try to work
        # backwards to find the index of the character that generated 'index'.
        # From the puzzle input we know that:
        # step_start          is copied from step_n + step_n
        # step_start + 1      is copied from step_n + step_n - 1
        # step_start + offset is copied from step_n + step_n - offset
        # step_start + step_n is copied from step_n
        offset = index - step_start
        index = step_n + (step_n - offset)

    return seed[index]


def solve(seed, start, length):
    return "".join(letter_at(seed, p) for p in range(start, start + length))


seed, start, length = sys.stdin.read().splitlines()
seed = seed.split(": ")[1]
start = int(start.split(": ")[1])
length = int(length.split(": ")[1])

print(solve(seed, start, length))
print(solve(seed, start + 100000000000000, length))
