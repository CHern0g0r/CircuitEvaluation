import pickle
import networkx as nx
from pathlib import Path

from aigevaluation.metrics import (
    and_gate_count,
    depth,
    is_structurally_valid,
    structural_signature,
    structural_validity,
)


_DATA_PKL = Path(__file__).resolve().parent / "data.pkl"


def _and_not_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("i1", type="INPUT")
    graph.add_node("and", type="AND")
    graph.add_node("not", type="NOT")
    graph.add_node("o0", type="OUTPUT")
    graph.add_edge("i0", "and")
    graph.add_edge("i1", "and")
    graph.add_edge("and", "not")
    graph.add_edge("not", "o0")
    return graph


def test_structural_validity_accepts_valid_graph() -> None:
    graph = _and_not_graph()
    result = structural_validity(graph, expected_inputs=2, expected_outputs=1)

    assert result.ok
    assert is_structurally_valid(graph)


def test_structural_validity_rejects_cycle() -> None:
    graph = _and_not_graph()
    graph.add_edge("not", "and")

    result = structural_validity(graph)

    assert not result.ok
    assert "DAG" in result.errors[0]


def test_structural_validity_rejects_bad_fanin_and_dangling_internal() -> None:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("and", type="AND")
    graph.add_node("o0", type="OUTPUT")
    graph.add_node("dangling", type="NOT")
    graph.add_edge("i0", "and")
    graph.add_edge("and", "o0")

    result = structural_validity(graph)

    assert not result.ok
    assert any("AND" in error and "fan-in" in error for error in result.errors)
    assert any("dangling" in error for error in result.errors)


def test_structural_validity_rejects_count_mismatch() -> None:
    result = structural_validity(
        _and_not_graph(),
        expected_inputs=3,
        expected_outputs=1,
    )

    assert not result.ok
    assert any("expected 3" in error for error in result.errors)


def test_structural_validity_for_example_graphs() -> None:
    with _DATA_PKL.open("rb") as fp:
        circuits = pickle.load(fp)

    for tt, graph in circuits.items():
        assert structural_validity(graph).ok


def test_structural_signature_is_commutative_for_and() -> None:
    graph_a = _and_not_graph()
    graph_b = nx.DiGraph()
    graph_b.add_node("i0", type="INPUT")
    graph_b.add_node("i1", type="INPUT")
    graph_b.add_node("and", type="AND")
    graph_b.add_node("not", type="NOT")
    graph_b.add_node("o0", type="OUTPUT")
    graph_b.add_edge("i1", "and")
    graph_b.add_edge("i0", "and")
    graph_b.add_edge("and", "not")
    graph_b.add_edge("not", "o0")

    assert structural_signature(graph_a) == structural_signature(graph_b)


def test_and_gate_count_excludes_not_nodes() -> None:
    graph = _and_not_graph()

    assert and_gate_count(graph) == 1
    assert depth(graph) == 2


def test_inverted_edge_graph_is_normalized_for_size() -> None:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("i1", type="INPUT")
    graph.add_node("and", type="AND")
    graph.add_node("o0", type="OUTPUT")
    graph.add_edge("i0", "and", type="REG")
    graph.add_edge("i1", "and", type="REG")
    graph.add_edge("and", "o0", type="INV")

    assert is_structurally_valid(graph)
    assert and_gate_count(graph) == 1
    assert depth(graph) == 2


def test_inverted_edge_normalization_avoids_numeric_node_collision() -> None:
    graph = nx.DiGraph()
    graph.add_node(0, type="INPUT")
    graph.add_node(1, type="OUTPUT")
    graph.add_node(4, type="OUTPUT")
    graph.add_edge(0, 1, type="REG")
    graph.add_edge(0, 4, type="INV")

    assert is_structurally_valid(graph, expected_inputs=1, expected_outputs=2)
    assert and_gate_count(graph) == 0
