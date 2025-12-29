import time
from pysat.solvers import Glucose3

def parse_clq_file(file_path):
    """
    Parse a DIMACS .clq graph file.

    Returns:
        nodes (int): number of vertices
        edges (list[tuple[int, int]]): list of edges
    """
    nodes = 0
    edges = []

    with open(file_path, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("p edge"):
                parts = line.split()
                nodes = int(parts[2])
            elif line.startswith("e"):
                _, u, v = line.split()
                edges.append((int(u), int(v)))

    return nodes, edges


def generate_cnf(nodes, edges, k):
    """
    Generate CNF clauses for the k-Independent Set problem.

    Encoding:
    - I(i,l): node i is assigned to position l
    - X(i): node i is selected

    Returns:
        clauses (list[list[int]])
        X (dict[int, int]): mapping node -> variable
    """
    clauses = []
    var_counter = 1

    # I(i,l) variables
    I = {}
    for i in range(1, nodes + 1):
        for l in range(1, k + 1):
            I[(i, l)] = var_counter
            var_counter += 1

    # X(i) variables
    X = {}
    for i in range(1, nodes + 1):
        X[i] = var_counter
        var_counter += 1

    # Each position l has exactly one node
    for l in range(1, k + 1):
        clauses.append([I[(i, l)] for i in range(1, nodes + 1)])
        for i in range(1, nodes + 1):
            for j in range(i + 1, nodes + 1):
                clauses.append([-I[(i, l)], -I[(j, l)]])

    # Each node appears in at most one position
    for i in range(1, nodes + 1):
        for l1 in range(1, k):
            for l2 in range(l1 + 1, k + 1):
                clauses.append([-I[(i, l1)], -I[(i, l2)]])

    # Link X(i) <-> OR_l I(i,l)
    for i in range(1, nodes + 1):
        clauses.append([-X[i]] + [I[(i, l)] for l in range(1, k + 1)])
        for l in range(1, k + 1):
            clauses.append([-I[(i, l)], X[i]])

    # Independent set constraint
    for u, v in edges:
        clauses.append([-X[u], -X[v]])

    return clauses, X


def solve_independent_set(file_path, k, measure_time=True):
    """
    Solve the k-Independent Set problem for a given graph.

    Args:
        file_path (str): path to DIMACS .clq graph
        k (int): size of the independent set
        measure_time (bool): if True, return runtime

    Returns:
        solution (list[int] | None): nodes in the independent set, or None
        runtime (float | None)
    """
    nodes, edges = parse_clq_file(file_path)

    if k > nodes:
        return None, None

    clauses, X = generate_cnf(nodes, edges, k)

    start = time.time()
    with Glucose3() as solver:
        for clause in clauses:
            solver.add_clause(clause)

        if not solver.solve():
            runtime = time.time() - start if measure_time else None
            return None, runtime

        model = solver.get_model()
        solution = [
            i for i in range(1, nodes + 1)
            if model[X[i] - 1] > 0
        ]

    runtime = time.time() - start if measure_time else None
    return solution, runtime
