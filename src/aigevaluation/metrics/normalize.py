from __future__ import annotations

import networkx as nx

from aigevaluation.graph.utils import convert_to_node_inverted


def node_type(graph: nx.DiGraph, node) -> str | None:
    value = graph.nodes[node].get("type")
    if value is None:
        value = graph.nodes[node].get("node_type")
    if value is None:
        return None
    return str(value)


def edge_type(data: dict) -> str:
    return str(data.get("type") or data.get("edge_type") or "REG")


def has_inverted_edges(graph: nx.DiGraph) -> bool:
    return any(edge_type(data) == "INV" for _, _, data in graph.edges(data=True))


def normalize_graph(graph: nx.DiGraph) -> nx.DiGraph:
    """Return a NOT-node graph suitable for metrics and simulation."""
    if has_inverted_edges(graph):
        return convert_to_node_inverted(graph)
    return graph.copy()
