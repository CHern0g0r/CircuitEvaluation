# Metrics

## 2. Validity

I recommend splitting validity into two related metrics:

## 2.1 Structural Validity

A generated object is structurally valid if it is a well-formed Boolean circuit.

Possible definition:

[
\text{Structural Validity} =
\frac{
# \text{ structurally valid generated circuits}
}{
# \text{ generated circuits}
}
]

A circuit is structurally valid if:

1. It is a directed acyclic graph.
3. It has the expected number of primary inputs.
4. It has the expected number of primary outputs.
5. Every non-input node has a valid gate type.
6. Every gate has the correct fan-in.
7. Every output is connected to a valid source node.
8. There are no dangling internal nodes.
9. Node labels, gate attributes, constants, and input/output markers are consistent.

Gate constraints:

| Gate            | Fan-in |
| --------------- | -----: |
| NOT             |      1 |
| AND             |      2 |


---

## 2.2 Functional Validity / Correctness

In conditional generation, a circuit should implement the requested Boolean function.

Possible definition:

[
\text{Functional Correctness} =
\frac{
# \text{ generated circuits implementing target function}
}{
# \text{ generated circuits}
}
]

However, I recommend computing it only for structurally valid circuits and then reporting both versions:

### Strict functional validity

Invalid circuits count as incorrect.

[
\text{Strict Functional Validity} =
\frac{
# \text{ structurally valid circuits that match target function}
}{
# \text{ generated circuits}
}
]

### Conditional functional accuracy

Only structurally valid circuits are considered.

[
\text{Functional Accuracy Among Valid} =
\frac{
# \text{ structurally valid circuits that match target function}
}{
# \text{ structurally valid generated circuits}
}
]

Both are useful. The first tells you total model success rate. The second tells you whether valid circuits are semantically correct.

### Truth-table based correctness

For small input sizes, truth tables are the cleanest canonical representation.

For larger `n`, full truth tables become infeasible because they require (2^n) evaluations. In that case, support approximate or symbolic alternatives:

1. Random simulation over sampled inputs.
2. SAT-based equivalence checking.
3. BDD-based canonicalization.
4. AIG/ABC-based equivalence checking.
5. Hashing over sampled evaluations for approximate metrics.

---

# 3. Uniqueness

Two circuits may be structurally different but compute the same Boolean function. In synthesis evaluation, functional uniqueness is usually more meaningful than graph uniqueness.

## 3.1 Functional Uniqueness

For unconditional generation:

[
\text{Functional Uniqueness} =
\frac{
# \text{ unique Boolean functions among valid generated circuits}
}{
# \text{ valid generated circuits}
}
]

Each generated circuit is converted to a canonical function representation, such as a truth table. Then you count unique truth tables.

For multi-output circuits, the truth table should include all output bits per input assignment:

```python
(
    (0, 1),
    (1, 0),
    (1, 1),
    ...
)
```

This signature is canonical as long as input and output ordering are fixed.

---

## 3.2 Structural Uniqueness

This metric evaluates the number of unique graphs in the generated set.

[
\text{Structural Uniqueness} =
\frac{
# \text{ unique circuit structures}
}{
# \text{ valid generated circuits}
}
]

This captures architectural diversity, even when functions are the same.

But structural uniqueness is tricky because graph isomorphism with gate labels is needed.

I would define structural uniqueness as optional and clearly separate it from functional uniqueness.

---

## 3.3 Uniqueness in conditional generation

In conditional generation, functional uniqueness can be misleading.

Suppose the prompt asks for a circuit computing XOR. If all generated circuits are correct, they all have the same truth table. Functional uniqueness would be:

### Do not use functional uniqueness across outputs with the same condition.

Instead, use one of these:

### A. Structural diversity among correct circuits

[
\text{Conditional Structural Diversity} =
\frac{
# \text{ unique structures among correct circuits}
}{
# \text{ correct circuits}
}
]

This measures whether the model finds multiple implementations of the same function.

### B. Size diversity among correct circuits

For example:

```text
number of unique gate counts
number of unique depths
distribution of circuit sizes
```

### C. Per-condition success rate

For each target function, measure whether the model generated at least one correct circuit:

[
\text{Problem Solve Rate} =
\frac{
# \text{ target functions with at least one correct generated circuit}
}{
# \text{ target functions}
}
]

This is often more meaningful than uniqueness in conditional generation.

### D. Unique valid functions per condition

This is useful as an error-diversity metric, but not as a success metric.

For each condition, count how many different functions were generated. If the target is fixed, high functional diversity may indicate inconsistency rather than quality.

So I would define it as:

[
\text{Off-target Functional Diversity}
]

not as “uniqueness.”

---

# 4. Novelty

Novelty can also be defined functionally or structurally.

## 4.1 Functional Novelty

For unconditional generation:

[
\text{Functional Novelty} =
\frac{
# \text{ valid generated circuits whose function is not in the training set}
}{
# \text{ valid generated circuits}
}
]


---

## 4.2 Structural Novelty


[
\text{Structural Novelty} =
\frac{
# \text{ valid generated circuits whose structure is not in the training set}
}{
# \text{ valid generated circuits}
}
]

This checks whether the exact topology or canonicalized graph was seen during training.

However, structural novelty alone can be misleading. A generated circuit may be structurally novel but compute a memorized function.

So I would report functional novelty as the primary metric and structural novelty as optional.

---

## 4.3 Novelty in conditional generation

In conditional generation, functional novelty may be inappropriate if the target function is from the train set. If the model is asked to produce a known training function, then a correct solution necessarily has non-novel function.

So I recommend:

### For conditional generation, define novelty over implementations, not functions.

For each generated correct circuit:

[
\text{Conditional Implementation Novelty} =
\frac{
# \text{ correct generated circuits structurally absent from train set}
}{
# \text{ correct generated circuits}
}
]

This answers:

> Given that the model produced the required function, did it find a new implementation?

You can additionally track whether the function itself was seen during training, but that should be metadata, not the main novelty score.


---

# 5. Important design choice: canonical signatures

Your library should probably revolve around signatures.

A signature is a hashable representation of either:

1. The Boolean function.
2. The circuit structure.
3. Basic circuit properties.

## Functional signature

For small input counts build a truth table for the circuit and store it as a numpy array.
Use aigverse to build a truth table.

## Structural signature

You can canonicalize the graph by:

1. Relabeling nodes in topological order.
2. Encoding each node as `(gate_type, sorted_input_signatures)` for commutative gates.
3. Producing a recursive expression-like hash.

Example:

```python
AND(INPUT[0], NOT(INPUT[1]))
```

For commutative gates:

```python
AND(a, b) == AND(b, a)
```

So sort child signatures for `AND`, `OR`, `XOR`, `NAND`, `NOR`, etc.

A simple recursive hash:

```python
def node_signature(graph, node):
    gate = graph.nodes[node]["type"]

    if gate == "INPUT":
        return f"IN:{graph.nodes[node]['index']}"

    parents = list(graph.predecessors(node))
    child_sigs = [node_signature(graph, p) for p in parents]

    if gate in {"AND", "OR", "XOR", "NAND", "NOR"}:
        child_sigs = sorted(child_sigs)

    return f"{gate}({','.join(child_sigs)})"
```

For multi-output circuits:

```python
structural_signature = tuple(
    node_signature(graph, output)
    for output in ordered_outputs
)
```

This will not catch every possible equivalence, but it is a strong first implementation.
