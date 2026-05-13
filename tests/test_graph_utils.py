import pickle
# import pytest
from pathlib import Path

import networkx as nx

from aigevaluation.graph.utils import (
    convert_to_edge_inverted,
    convert_to_node_inverted
)

_DATA_PKL = Path(__file__).resolve().parent / "data.pkl"


def _semantic_node_type(data: dict) -> str:
    return str(data.get("type") or data.get("node_type"))


def _semantic_edge_type(data: dict) -> str:
    return str(data.get("type") or data.get("edge_type") or "REG")


def test_convert_to_edge_inverted() -> None:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("i1", type="INPUT")
    graph.add_node("o0", type="OUTPUT")
    graph.add_node("and", type="AND")
    graph.add_node("not", type="NOT")
    graph.add_edge("i0", "and")
    graph.add_edge("i1", "and")
    graph.add_edge("and", "not")
    graph.add_edge("not", "o0")
    converted = convert_to_edge_inverted(graph)
    assert converted.number_of_nodes() == 4
    assert converted.number_of_edges() == 3


# @pytest.mark.skip()
def test_convert_to_node_inverted() -> None:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("i1", type="INPUT")
    graph.add_node("o0", type="OUTPUT")
    graph.add_node("and", type="AND")
    graph.add_edge("i0", "and", type="REG")
    graph.add_edge("i1", "and", type="REG")
    graph.add_edge("and", "o0", type="INV")
    converted = convert_to_node_inverted(graph)
    assert converted.number_of_nodes() == 5
    assert converted.number_of_edges() == 4


# TODO: more precise graph isomorphism test
# @pytest.mark.skip()
def test_convert_bidirectional() -> None:
    with _DATA_PKL.open("rb") as fp:
        graphs: dict[str, nx.DiGraph] = pickle.load(fp)

    for _, original in graphs.items():
        edge_form = convert_to_edge_inverted(original)
        restored = convert_to_node_inverted(edge_form)

        assert original.number_of_nodes() == restored.number_of_nodes()
        assert original.number_of_edges() == restored.number_of_edges()

        # assert nx.utils.graphs_equal(
        #     edge_form, edge_again
        # ), f"edge-inverted IR must round-trip unchanged for fixture {name!r}"
