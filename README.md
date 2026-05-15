# AIGEvaluation

Metrics for evaluating Boolean circuit synthesis outputs from ML models.

## Graph Schema

Circuits are `networkx.DiGraph` objects with AIG-style node types:

- `INPUT`
- `AND`
- `NOT`
- `OUTPUT`

Node type can be stored as `type` or `node_type`. Edge inversion is supported:
graphs with `type="INV"` or `edge_type="INV"` edges are normalized internally to
NOT-node form before validation, simulation, signatures, and size/depth metrics.

## Metrics API

The main batch API is:

```python
from aigevaluation.metrics import evaluate_batch

report = evaluate_batch(generated_graphs, targets=target_truth_tables)
```

For conditional generation:

```python
from aigevaluation.metrics import evaluate_conditional_batch

report = evaluate_conditional_batch(
    generated_by_condition,
    targets_by_condition,
)
```

Focused helpers are also exported:

- `functional_signature(graph)`
- `structural_signature(graph)`
- `structural_validity(graph)`
- `is_structurally_valid(graph)`
- `and_gate_count(graph)`
- `depth(graph)`

## Definitions

Functional signatures are full truth tables and are intended for small input
counts. Multi-output functions are represented as a `frozenset[bytes]` of
packed output columns (one byte vector per output, minterm `m` in bit `m % 8`
of byte `m // 8`), matching `TruthTable` equality. String targets such as
`"01"` or `"01_10"` are still accepted by `evaluate_batch` / `target_signature`
and converted to the same packed form.

Circuit size is the number of `AND` gates only. `NOT` gates are not counted as
size in v1; depth is reported separately.
