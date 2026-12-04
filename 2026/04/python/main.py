import sys


def solve(barcode):
    # We test every possible chunk size from 1 to the length of the barcode
    # For each chunk size, we check if each chunk has a conflict:
    # For example for string "o??v???y" and chunk size 3, we have:
    # * chunks ["o??", "v??", "?y"]
    # * conflict on first position: "o", "v", "?" -> conflict
    # * no conflict on any position means that we solved the barcode
    for chunk_size in range(1, len(barcode) + 1):
        if all(
            len(set(barcode[p::chunk_size]) - {"?"}) <= 1
            for p in range(chunk_size)
        ):
            return chunk_size


_input = sys.stdin.read().splitlines()

print(sum(map(solve, _input)))
print(solve("".join(_input)))
