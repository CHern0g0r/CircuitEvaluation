import networkx as nx

from aigevaluation.metrics import evaluate_batch, evaluate_conditional_batch


def _wire_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("o0", type="OUTPUT")
    graph.add_edge("i0", "o0")
    return graph


def _not_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("not", type="NOT")
    graph.add_node("o0", type="OUTPUT")
    graph.add_edge("i0", "not")
    graph.add_edge("not", "o0")
    return graph


def _and_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("i1", type="INPUT")
    graph.add_node("and", type="AND")
    graph.add_node("o0", type="OUTPUT")
    graph.add_edge("i0", "and")
    graph.add_edge("i1", "and")
    graph.add_edge("and", "o0")
    return graph


def _invalid_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("o0", type="OUTPUT")
    graph.add_edge("o0", "i0")
    return graph


def test_batch_reports_and_count_summary():
    report = evaluate_batch([_wire_graph(), _not_graph(), _and_graph()])

    assert report.structural_validity_rate == 1.0
    assert report.and_count_summary is not None
    assert report.and_count_summary.distribution == {0: 2, 1: 1}
    assert report.and_count_summary.unique == 2


def test_conditional_report_tracks_solve_rate_and_and_count_diversity():
    report = evaluate_conditional_batch(
        {
            "identity": [_wire_graph(), _not_graph()],
            "and": [_wire_graph(), _and_graph()],
        },
        {
            "identity": "01",
            "and": "0001",
        },
    )

    assert report.total_conditions == 2
    assert report.solved_conditions == 2
    assert report.problem_solve_rate == 1.0
    assert report.correct_samples == 2
    assert report.conditions[0].and_count_diversity_among_correct == 1
