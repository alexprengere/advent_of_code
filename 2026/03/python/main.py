import sys
import itertools

grid = set()

for y, row in enumerate(sys.stdin):
    for x, cell in enumerate(row.strip()):
        if cell == "#":
            grid.add(complex(x, y))


squares_1 = 0
squares_2 = 0

sorted_grid = sorted(grid, key=lambda p: (p.real, p.imag))

for p, q in itertools.combinations(sorted_grid, 2):
    # Treat p -> q as one side, and construct a complete square to check from it.
    # We compute its vector "v = q - p", a 90-degree turn gives w = v * i = (-dy, dx):
    #
    #              v = (dx, dy)
    #        p --------------------- q
    #        |                       |
    #      w |                       | w
    #        |                       |
    #        |                       |
    #        r --------------------- s
    #              v = (dx, dy)
    #
    # Thus r = p + w and s = q + w. Sorting the points and keeping only sides
    # directed downward selects one orientation for each square.
    v = q - p
    # The global idea is to iterate over all pairs of points (p, q), but to avoid
    # overcounting, we only consider vectors that point in a specific "quadrant".
    # As we sorted the points, we already have p.real <= q.real, so we only need
    # to check the imaginary part.
    if v.imag <= 0:
        continue
    w = v * 1j
    r = p + w
    if r in grid:
        s = q + w
        if s in grid:
            squares_2 += 1
            if v.real == 0:
                squares_1 += 1

# The ordering and direction filter make each square count exactly once.
print(squares_1)
print(squares_2)
