import networkx as nx

from aigevaluation.metrics import (
    and_gate_count,
    depth,
    structural_signature,
    structural_validity,
)


def edge_inverted_and_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_node("i0", type="INPUT")
    graph.add_node("i1", type="INPUT")
    graph.add_node("and", type="AND")
    graph.add_node("o0", type="OUTPUT")
    graph.add_edge("i0", "and", type="REG")
    graph.add_edge("i1", "and", type="REG")
    graph.add_edge("and", "o0", type="INV")
    return graph


if __name__ == "__main__":
    graph = edge_inverted_and_graph()
    result = structural_validity(graph, expected_inputs=2, expected_outputs=1)
    print(f"valid: {result.ok}")
    print(f"AND count: {and_gate_count(graph)}")
    print(f"depth: {depth(graph)}")
    print(f"structural signature: {structural_signature(graph)}")
