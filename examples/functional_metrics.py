import networkx as nx

from aigevaluation.metrics import evaluate_batch


def identity_graph() -> nx.DiGraph:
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
    report = evaluate_batch(
        [identity_graph(), not_graph()],
        targets=["01", "10"],
    )
    print(f"structural validity: {report.structural_validity_rate:.3f}")
    print(f"strict functional validity: {report.strict_functional_validity:.3f}")
    print(f"functional uniqueness: {report.functional_uniqueness:.3f}")
