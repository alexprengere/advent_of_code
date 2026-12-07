import sys
import enum
from collections import defaultdict


class Cat(enum.Enum):
    ABSOLUTE = 1
    RELATIVE = 2
    BETWEEN = 3


# Rules are keyed by the name they define.
rules: dict[str, list[tuple[Cat, tuple]]] = defaultdict(list)

for row in sys.stdin:
    row = row.rstrip()
    if "is at" in row:
        name, _, coords = row.partition(" is at ")
        x, y = map(int, coords.split(","))
        rule_cat, rule_args = Cat.ABSOLUTE, (x, y)
    elif "is" in row and "from" in row:
        name, _, rest = row.partition(" is ")
        offset, _, ref = rest.partition(" from ")
        dx, dy = map(int, offset.split(","))
        rule_cat, rule_args = Cat.RELATIVE, (dx, dy, ref)
    elif "is between" in row:
        name, _, rest = row.partition(" is between ")
        ref1, _, ref2 = rest.partition(" and ")
        rule_cat, rule_args = Cat.BETWEEN, (ref1, ref2)
    else:
        raise ValueError(f"Invalid rule: {row}")
    rules[name].append((rule_cat, rule_args))


# PART 1
#
def topological_sort(graph):
    # Kahn's algorithm for topological sorting.
    # Note that we could use graphlib.
    in_degree = dict.fromkeys(graph, 0)
    for node in graph:
        for neighbor in graph[node]:
            in_degree[neighbor] += 1

    queue = [node for node in in_degree if in_degree[node] == 0]
    sorted_order = []
    while queue:
        node = queue.pop()
        sorted_order.append(node)
        for neighbor in graph.get(node, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    if len(sorted_order) != len(in_degree):
        raise ValueError("Graph has at least one cycle")

    return sorted_order


# Build the directed graph of dependencies for relative rules
graph = defaultdict(set)
for name, named_rules in rules.items():
    if name not in graph:
        graph[name] = set()
    for rule_cat, rule_args in named_rules:
        match rule_cat:
            case Cat.RELATIVE:
                _, _, ref = rule_args
                graph[ref].add(name)
            case Cat.BETWEEN:
                ref1, ref2 = rule_args
                graph[ref1].add(name)
                graph[ref2].add(name)
graph = dict(graph)


def process_rule(grid, rule_cat, rule_args):
    match rule_cat:
        case Cat.ABSOLUTE:
            x, y = rule_args
            return x, y
        case Cat.RELATIVE:
            dx, dy, ref = rule_args
            if ref not in grid:
                return None
            x_ref, y_ref = grid[ref]
            return x_ref + dx, y_ref + dy
        case Cat.BETWEEN:
            ref1, ref2 = rule_args
            if ref1 not in grid or ref2 not in grid:
                return None
            x1, y1 = grid[ref1]
            x2, y2 = grid[ref2]
            return (x1 + x2) // 2, (y1 + y2) // 2


# Visit the rules in topological order and compute the coordinates
grid = {}

for name in topological_sort(graph):
    # A rule may reference a name for which there are no rules.
    if name not in rules:
        continue
    for rule_cat, rule_args in rules[name]:
        coords = process_rule(grid, rule_cat, rule_args)
        if coords is not None:
            grid[name] = coords
            break

# Show the coordinates of the SHOVEL for part 1
sx, sy = grid["SHOVEL"]
print(f"{sx},{sy}")


# PART 2
#
from z3 import Real, Solver, sat


def add_constraint(solver, name, rule_cat, rule_args):
    match rule_cat:
        case Cat.ABSOLUTE:
            x, y = rule_args
            solver.add(Real(name + "_x") == x)
            solver.add(Real(name + "_y") == y)
        case Cat.RELATIVE:
            dx, dy, ref = rule_args
            solver.add(Real(name + "_x") == Real(ref + "_x") + dx)
            solver.add(Real(name + "_y") == Real(ref + "_y") + dy)
        case Cat.BETWEEN:
            ref1, ref2 = rule_args
            solver.add(2 * Real(name + "_x") == Real(ref1 + "_x") + Real(ref2 + "_x"))
            solver.add(2 * Real(name + "_y") == Real(ref1 + "_y") + Real(ref2 + "_y"))


solver = Solver()
for name in rules:
    for rule_cat, rule_args in rules[name]:
        add_constraint(solver, name, rule_cat, rule_args)

result = solver.check()
assert result == sat
model = solver.model()

# Show the X coordinates for part 2
sx = model[Real("X_x")].as_long()
sy = model[Real("X_y")].as_long()
print(f"{sx},{sy}")
