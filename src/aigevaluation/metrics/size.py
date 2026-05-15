from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

import networkx as nx

from aigevaluation.metrics.normalize import node_type, normalize_graph
from aigevaluation.metrics.types import NumericSummary


def and_gate_count(graph: nx.DiGraph) -> int:
    graph = normalize_graph(graph)
    return sum(1 for node in graph.nodes if node_type(graph, node) == "AND")


def depth(graph: nx.DiGraph) -> int:
    """Longest input-to-output path measured in internal gate nodes."""
    graph = normalize_graph(graph)
    levels: dict[object, int] = {}
    for node in nx.topological_sort(graph):
        kind = node_type(graph, node)
        if kind == "INPUT":
            levels[node] = 0
            continue
        parent_level = max((levels[parent] for parent in graph.predecessors(node)), default=0)
        if kind in {"AND", "NOT"}:
            levels[node] = parent_level + 1
        else:
            levels[node] = parent_level
    outputs = [node for node in graph.nodes if node_type(graph, node) == "OUTPUT"]
    return max((levels[output] for output in outputs), default=0)


def numeric_summary(values: Iterable[int]) -> NumericSummary | None:
    values = tuple(values)
    if not values:
        return None
    distribution = dict(sorted(Counter(values).items()))
    return NumericSummary(
        count=len(values),
        unique=len(distribution),
        minimum=min(values),
        mean=sum(values) / len(values),
        maximum=max(values),
        distribution=distribution,
    )
