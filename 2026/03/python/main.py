import sys
import itertools


grid = set()

for y, row in enumerate(sys.stdin):
    for x, cell in enumerate(row.strip()):
        if cell == "#":
            grid.add(complex(x, y))


squares_1 = set()
squares_2 = set()

for p, q in itertools.combinations(grid, 2):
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
    # Thus r = p + w and s = q + w. The square on the other side of
    # p -> q would use -w = (dy, -dx), which is also what reversing the
    # side to q -> p would find. We do not process q -> p separately:
    # that square is found when one of its other (mirror) edges is processed,
    # since every pair of grid points is considered.
    w = (q - p) * 1j
    r = p + w
    if r in grid:
        s = q + w
        if s in grid:
            points = frozenset([p, q, r, s])
            squares_2.add(points)
            if w.real == 0 or w.imag == 0:  # w is | or -
                squares_1.add(points)

print(len(squares_1))
print(len(squares_2))
