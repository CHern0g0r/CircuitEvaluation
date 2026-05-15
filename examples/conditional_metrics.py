import networkx as nx

from aigevaluation.metrics import evaluate_conditional_batch


def wire_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("o0", type="OUTPUT")
    graph.add_edge("i0", "o0")
    return graph


def not_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("not", type="NOT")
    graph.add_node("o0", type="OUTPUT")
    graph.add_edge("i0", "not")
    graph.add_edge("not", "o0")
    return graph


if __name__ == "__main__":
    report = evaluate_conditional_batch(
        {
            "identity": [wire_graph(), not_graph()],
            "negation": [wire_graph(), not_graph()],
        },
        {
            "identity": "01",
            "negation": "10",
        },
    )
    print(f"problem solve rate: {report.problem_solve_rate:.3f}")
    print(f"correct samples: {report.correct_samples}/{report.total_samples}")
