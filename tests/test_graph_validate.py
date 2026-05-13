"""
Tests for graph validation
(boolean / AIG-style circuits as NetworkX DiGraphs).
"""

import networkx as nx
import pytest

from aigevaluation.graph.validate import validate_graph


def _minimal_valid_dag() -> nx.DiGraph:
    """A small acyclic graph with allowed node and edge type attributes."""
    g = nx.DiGraph()
    g.add_node("in0", type="INPUT")
    g.add_node("out0", type="OUTPUT")
    g.add_edge("in0", "out0", type="REG")
    return g


def test_validate_graph_accepts_minimal_valid_dag() -> None:
    graph = _minimal_valid_dag()
    ok, message = validate_graph(graph)
    assert ok is True
    assert message == ""


def test_validate_graph_rejects_cycle() -> None:
    graph = nx.DiGraph()
    graph.add_node('i0', type='INPUT')
    graph.add_node('o0', type='OUTPUT')
    graph.add_node('and', type='AND')
    graph.add_node('not', type='NOT')
    graph.add_edge('i0', 'and')
    graph.add_edge('and', 'not')
    graph.add_edge('not', 'and')
    graph.add_edge('not', 'o0')

    ok, message = validate_graph(graph)
    assert ok is False
    assert message == "Not a DAG"


def test_validate_graph_rejects_node_without_type() -> None:
    graph = nx.DiGraph()
    graph.add_node("x")  # missing type / node_type
    graph.add_node("y", type="OUTPUT")
    graph.add_edge("x", "y", type="REG")

    ok, message = validate_graph(graph)
    assert ok is False
    assert message == "Node type not found"


@pytest.mark.parametrize(
    ("node_key", "node_value"),
    [
        ("type", "INPUT"),
        ("node_type", "OUTPUT"),
    ],
)
def test_validate_graph_accepts_node_type_under_either_attr_name(
    node_key: str, node_value: str
) -> None:
    graph = nx.DiGraph()
    graph.add_node("n0", **{node_key: node_value})
    graph.add_node("n1", type="AND")
    graph.add_edge("n0", "n1", type="INV")

    ok, message = validate_graph(graph)
    assert ok is True
    assert message == ""
