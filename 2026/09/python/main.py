import sys

_input = sys.stdin.read().splitlines()

# Grid is indexed by (row, column), with rows growing downwards
MAX_R = len(_input) - 1
MAX_C = len(_input[0]) - 1

# (dr, dc) offsets for up, down, left, right
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
# For each pipe, the two directions it connects to
CONNECTIONS = {
    "F": {(1, 0), (0, 1)},
    "7": {(1, 0), (0, -1)},
    "L": {(-1, 0), (0, 1)},
    "J": {(-1, 0), (0, -1)},
    "-": {(0, -1), (0, 1)},
    "|": {(-1, 0), (1, 0)},
}

# The state is split in two:
# - board: known cells only, (row, column) -> pipe or "#" (wall, not on the loop)
# - unknowns: coordinates of the cells still to fill ("." in the input)
# A cell is moved from unknowns to board once its pipe is known.
board: dict[tuple[int, int], str] = {}
unknowns = set()

for rn, row in enumerate(_input):
    for cn, cell in enumerate(row):
        coords = (rn, cn)
        if cell == ".":
            unknowns.add(coords)
        else:
            board[coords] = cell

# Number of cells the final loop must go through (known pipes + unknown cells)
N_PIPES = sum(cell != "#" for cell in board.values()) + len(unknowns)

# Box-drawing characters used to display the board, "?" being an unknown cell
GLYPHS = {
    ".": "?",
    "#": "█",
    "F": "┌",
    "7": "┐",
    "L": "└",
    "J": "┘",
    "-": "─",
    "|": "│",
}


def show(board):
    for rn in range(MAX_R + 1):
        print("".join(GLYPHS[board.get((rn, cn), ".")] for cn in range(MAX_C + 1)))


def in_bounds(rn, cn):
    return 0 <= rn <= MAX_R and 0 <= cn <= MAX_C


# Print cost of each cell type, multiplied by a position factor in compute_cost
COST = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def compute_cost(board):
    total_cost = 0
    for (rn, cn), cell in board.items():
        if cell == "#":
            continue
        position_factor = 1 + rn + 1000 * cn
        total_cost += COST[cell] * position_factor
    return total_cost


def guess(board, coords):
    # Return the pipes that can go at coords, given its known neighbors: each side
    # must connect if and only if the neighbor on that side connects back.
    # Out-of-bounds neighbors act as walls, unknown neighbors do not constrain.
    neighbors = {}
    for dr, dc in DIRECTIONS:
        nr, nc = coords[0] + dr, coords[1] + dc
        if in_bounds(nr, nc):
            if (nr, nc) in board:
                neighbors[dr, dc] = board[nr, nc]
        else:
            neighbors[dr, dc] = "#"

    possibilities = set("F7LJ-|")

    # 1: no incoming connection from above
    #  X
    #  C
    # 2: incoming connection from above
    #  |
    #  C
    if (top := neighbors.get((-1, 0))) is not None:
        if top in "#LJ-":
            possibilities -= set("LJ|")
        elif top in "F7|":
            possibilities &= set("LJ|")

    # 1: no incoming connection from below
    #  C
    #  #
    # 2: incoming connection from below
    #  C
    #  |
    if (bottom := neighbors.get((1, 0))) is not None:
        if bottom in "#F7-":
            possibilities -= set("F7|")
        elif bottom in "LJ|":
            possibilities &= set("F7|")

    # 1: no incoming connection from the left
    #  #C
    # 2: incoming connection from the left
    #  -C
    if (left := neighbors.get((0, -1))) is not None:
        if left in "#7J|":
            possibilities -= set("7J-")
        elif left in "FL-":
            possibilities &= set("7J-")

    # 1: no incoming connection from the right
    #  C#
    # 2: incoming connection from the right
    #  C-
    if (right := neighbors.get((0, 1))) is not None:
        if right in "#FL|":
            possibilities -= set("FL-")
        elif right in "7J-":
            possibilities &= set("FL-")

    return possibilities


def evolve(board, unknowns, todo=None):
    # Constraint propagation: fill in place every cell having a single possibility.
    # "todo" holds the cells to (re)check, all unknowns by default.
    # If a cell is filled, its neighbors are added to todo for rechecking.
    todo = set(unknowns if todo is None else todo)
    while todo:
        coords = todo.pop()
        if coords not in unknowns:
            continue
        possibilities = guess(board, coords)
        if len(possibilities) == 1:
            board[coords] = possibilities.pop()
            unknowns.remove(coords)
            for dr, dc in DIRECTIONS:
                todo.add((coords[0] + dr, coords[1] + dc))


def loop_length(board, cells):
    # Follow the pipe from each cell until we reach an open end or come back to
    # the start, returning the length of the first closed loop found (0 if none).
    # As each pipe has exactly two ends, walking in one direction is enough.
    # Cells already walked through are skipped, so each path is followed once.
    visited = set()
    for start in cells:
        if start in visited or board[start] == "#":
            continue
        prev, coords, length = None, start, 1
        while True:
            visited.add(coords)
            # Next we find the neighbor of coords that is connected to it,
            # but not the one we came from.
            for dr, dc in CONNECTIONS[board[coords]]:
                next_coords = coords[0] + dr, coords[1] + dc
                if next_coords != prev:
                    break
            next_cell = board.get(next_coords, "#")
            # If the next cell is a wall or does not connect back, the path ends.
            if next_cell == "#" or (-dr, -dc) not in CONNECTIONS[next_cell]:
                break
            if next_coords == start:
                return length
            prev, coords, length = coords, next_coords, length + 1
    return 0


def viable_moves(board, unknowns, coords):
    # Lookahead: try each possibility for coords on a copy of the state, propagate
    # with evolve, and discard those closing a loop smaller than the full one.
    # Returns the resulting (board, unknowns) states for the remaining possibilities.
    viable = []
    for new_cell in guess(board, coords):
        new_board = board.copy()
        new_unknowns = unknowns.copy()
        new_board[coords] = new_cell
        new_unknowns.remove(coords)
        evolve(
            new_board,
            new_unknowns,
            [(coords[0] + dr, coords[1] + dc) for dr, dc in DIRECTIONS],
        )
        # Any new loop goes through a filled cell, and must be the full loop
        if loop_length(new_board, unknowns - new_unknowns) in (0, N_PIPES):
            viable.append((new_board, new_unknowns))
    return viable


def force(board, unknowns):
    # Core solver: repeatedly scan unknown cells with viable_moves, committing
    # the cells having a single viable move, until a full scan forces nothing.
    # Cells without any viable move are left unknown (no solution).
    # The input is crafted so that the "only one way to avoid a small loop"
    # rule is enough to solve the puzzle, without any backtracking.
    updated = True
    while updated:
        updated = False
        for coords in list(unknowns):
            if coords not in unknowns:
                continue
            viable = viable_moves(board, unknowns, coords)
            if len(viable) == 1:
                board, unknowns = viable[0]
                updated = True
    return board, unknowns


# PART 1
#
# print()
# show(board)
evolve(board, unknowns)
# print()
# show(board)
print(compute_cost(board))


# PART 2
#
solution, remaining = force(board, unknowns)
# show(solution)
if not remaining and loop_length(solution, solution) == N_PIPES:
    print(compute_cost(solution))
else:
    print("No solution found")  # backtracking would be needed to find a solution
