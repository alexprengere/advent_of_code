import sys
from itertools import batched


def solve(barcode):
    # We test every possible chunk size from 1 to the length of the barcode
    # For each chunk size, we check if each chunk has a conflict:
    # For example for string "o??v???y" and chunk size 3, we have:
    # * chunks ["o??", "v??", "?y"]
    # * conflict on first position: "o", "v", "?" -> conflict
    # * no conflict on any position means that we solved the barcode
    for chunk_size in range(1, len(barcode) + 1):
        chunks = list(batched(barcode, chunk_size))
        for p in range(chunk_size):
            possibilities = set()
            for chunk in chunks:
                if len(chunk) > p:
                    possibilities.add(chunk[p])
            if len(possibilities - {"?"}) > 1:
                break
        else:
            return chunk_size


_input = sys.stdin.read().splitlines()

print(sum(map(solve, _input)))
print(solve("".join(_input)))
