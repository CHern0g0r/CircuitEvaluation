import pickle
import networkx as nx
from pathlib import Path
from aigevaluation.metrics import (
    evaluate_batch,
    functional_signature,
    matches_target,
)
from aigevaluation.representation.truth_table import pack_truth_column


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


def _wire_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("o0", type="OUTPUT")
    graph.add_edge("i0", "o0")
    return graph


def test_functional_signature_matches_truth_table_string():
    assert functional_signature(_and_not_graph()) == frozenset(
        {pack_truth_column("1110")}
    )
    assert matches_target(_and_not_graph(), "1110")


def test_evaluate_batch_strict_and_valid_only_correctness():
    invalid = nx.DiGraph()
    invalid.add_node("i0", type="INPUT")
    invalid.add_node("and", type="AND")
    invalid.add_node("o0", type="OUTPUT")
    invalid.add_edge("i0", "and")
    invalid.add_edge("and", "o0")

    report = evaluate_batch(
        [_and_not_graph(), invalid],
        targets=["1110", "1110"],
    )

    assert report.total == 2
    assert report.structurally_valid == 1
    assert report.correct == 1
    assert report.strict_functional_validity == 0.5
    assert report.functional_accuracy_among_valid == 1.0
    assert report.samples[1].correct is False
    assert report.samples[1].error is not None


def test_functional_uniqueness_and_novelty_are_valid_only():
    report = evaluate_batch(
        [_and_not_graph(), _wire_graph()],
        train_functions={"1110"},
    )

    assert report.functional_uniqueness == 1.0
    assert report.functional_novelty == 0.5


def test_100_functional():
    with _DATA_PKL.open("rb") as fp:
        circuits = pickle.load(fp)

    report = evaluate_batch(
        [graph for _, graph in circuits.items()],
        targets=[tt for tt in circuits.keys()],
    )
    assert report.strict_functional_validity == 1.0
    assert report.functional_accuracy_among_valid == 1.0
    assert report.functional_uniqueness == 1.0
    assert report.functional_novelty is None
    assert report.structural_validity_rate == 1.0
    assert report.structural_uniqueness == 1.0
    assert report.structural_novelty is None


def test_50_functional():
    with _DATA_PKL.open("rb") as fp:
        circuits = pickle.load(fp)

    graphs = (
        [graph for _, graph in circuits.items()] +
        [graph for _, graph in circuits.items()]
    )
    tts = [tt for tt in circuits.keys()] + [tt for tt in circuits.keys()]

    report = evaluate_batch(
        graphs,
        targets=tts,
    )
    assert report.strict_functional_validity == 1.0
    assert report.functional_accuracy_among_valid == 1.0
    assert report.functional_uniqueness == 0.5
    assert report.functional_novelty is None
    assert report.structural_validity_rate == 1.0
    assert report.structural_uniqueness == 0.5
    assert report.structural_novelty is None
