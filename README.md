# independent_set_sat
# k-Independent Set via SAT

This repository implements a SAT-based solver for the k-Independent Set problem using PySAT (Glucose3). Given an undirected graph and an integer k, it determines whether an independent set of size k exists. The solver encodes vertex selection and independence constraints into CNF clauses and solves them with Glucose3. Graphs should be provided in DIMACS `.clq` format.

## Usage

```python
from independent_set_sat import solve_independent_set

solution, runtime = solve_independent_set("graph.clq", 5)
