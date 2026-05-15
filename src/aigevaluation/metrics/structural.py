from __future__ import annotations

import networkx as nx

from aigevaluation.metrics.normalize import node_type, normalize_graph
from aigevaluation.metrics.types import ValidationResult

_ALLOWED_NODE_TYPES = {"INPUT", "OUTPUT", "AND", "NOT"}


def structural_validity(
    graph: nx.DiGraph,
    *,
    expected_inputs: int | None = None,
    expected_outputs: int | None = None,
) -> ValidationResult:
    graph = normalize_graph(graph)
    errors: list[str] = []

    if graph.number_of_nodes() == 0:
        return ValidationResult(False, ("graph is empty",))

    if not nx.is_directed_acyclic_graph(graph):
        return ValidationResult(False, ("graph is not a DAG",))

    inputs = []
    outputs = []
    internals = []

    for node in graph.nodes:
        kind = node_type(graph, node)
        if kind is None:
            errors.append(f"node {node!r} is missing type")
            continue
        if kind not in _ALLOWED_NODE_TYPES:
            errors.append(f"node {node!r} has unsupported type {kind!r}")
            continue
        if kind == "INPUT":
            inputs.append(node)
        elif kind == "OUTPUT":
            outputs.append(node)
        else:
            internals.append(node)

        indeg = graph.in_degree(node)
        outdeg = graph.out_degree(node)
        if kind == "INPUT" and indeg != 0:
            errors.append(f"INPUT node {node!r} has fan-in {indeg}, expected 0")
        elif kind == "OUTPUT":
            if indeg != 1:
                errors.append(
                    f"OUTPUT node {node!r} has fan-in {indeg}, expected 1"
                )
            if outdeg != 0:
                errors.append(
                    f"OUTPUT node {node!r} has fan-out {outdeg}, expected 0"
                )
        elif kind == "AND":
            if indeg != 2:
                errors.append(f"AND node {node!r} has fan-in {indeg}, expected 2")
            if outdeg < 1:
                errors.append(f"AND node {node!r} is dangling")
        elif kind == "NOT":
            if indeg != 1:
                errors.append(f"NOT node {node!r} has fan-in {indeg}, expected 1")
            if outdeg < 1:
                errors.append(f"NOT node {node!r} is dangling")

    if expected_inputs is not None and len(inputs) != expected_inputs:
        errors.append(
            f"graph has {len(inputs)} inputs, expected {expected_inputs}"
        )
    if expected_outputs is not None and len(outputs) != expected_outputs:
        errors.append(
            f"graph has {len(outputs)} outputs, expected {expected_outputs}"
        )
    if not inputs:
        errors.append("graph has no INPUT nodes")
    if not outputs:
        errors.append("graph has no OUTPUT nodes")

    output_set = set(outputs)
    input_set = set(inputs)
    for node in internals:
        if not (nx.descendants(graph, node) & output_set):
            errors.append(f"internal node {node!r} does not reach an output")

    for output in outputs:
        if not (nx.ancestors(graph, output) & input_set):
            errors.append(f"OUTPUT node {output!r} is not driven by an input")

    return ValidationResult(not errors, tuple(errors))


def is_structurally_valid(
    graph: nx.DiGraph,
    *,
    expected_inputs: int | None = None,
    expected_outputs: int | None = None,
) -> bool:
    return structural_validity(
        graph,
        expected_inputs=expected_inputs,
        expected_outputs=expected_outputs,
    ).ok


def _structural_validity(graph: nx.DiGraph) -> bool:
    return is_structurally_valid(graph)


def structural_signature(graph: nx.DiGraph) -> str:
    graph = normalize_graph(graph)
    result = structural_validity(graph)
    if not result.ok:
        raise ValueError("; ".join(result.errors))

    inputs = sorted(
        (node for node in graph.nodes if node_type(graph, node) == "INPUT"),
        key=str,
    )
    input_index = {node: index for index, node in enumerate(inputs)}
    cache: dict[object, str] = {}

    def signature(node) -> str:
        if node in cache:
            return cache[node]
        kind = node_type(graph, node)
        if kind == "INPUT":
            value = f"IN:{input_index[node]}"
        elif kind == "OUTPUT":
            parent = next(iter(graph.predecessors(node)))
            value = signature(parent)
        elif kind == "NOT":
            parent = next(iter(graph.predecessors(node)))
            value = f"NOT({signature(parent)})"
        elif kind == "AND":
            parents = sorted(signature(parent) for parent in graph.predecessors(node))
            value = f"AND({parents[0]},{parents[1]})"
        else:
            raise ValueError(f"unsupported node type {kind!r}")
        cache[node] = value
        return value

    outputs = sorted(
        (node for node in graph.nodes if node_type(graph, node) == "OUTPUT"),
        key=str,
    )
    return "_".join(sorted(signature(output) for output in outputs))
