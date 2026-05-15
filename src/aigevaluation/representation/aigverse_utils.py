import networkx as nx
from aigverse.networks import Aig
from aigverse.algorithms import simulate as aigverse_simulate


def _node_type(graph: nx.DiGraph, node) -> str:
    data = graph.nodes[node]
    return str(data.get("type") or data.get("node_type"))


def _output_order_topo(graph: nx.DiGraph) -> list:
    outputs = {n for n in graph.nodes() if _node_type(graph, n) == "OUTPUT"}
    ordered: list = []
    for n in nx.topological_sort(graph):
        if n in outputs:
            ordered.append(n)
    return ordered


def input_count(graph: nx.DiGraph) -> int:
    return sum(1 for n in graph.nodes() if _node_type(graph, n) == "INPUT")


def _bit_reverse(value: int, n_bits: int) -> int:
    """
    Map canonical minterm index to aigverse truth-table row index
    (LSB <-> MSB swap).
    """
    return int(format(value, f"0{n_bits}b")[::-1], 2)


def nx_to_aigverse(graph: nx.DiGraph) -> Aig:
    """
    Build an aigverse Aig from a DAG with node types
    INPUT / AND / NOT / OUTPUT.

    Primary inputs are created in sorted node-id order
    (matches minterm MSB convention used in AIGEvaluation fixtures).
    Primary outputs follow first appearance in a topological order.
    """
    inputs = sorted(
        (n for n in graph.nodes() if _node_type(graph, n) == "INPUT"), key=str
    )
    outputs = _output_order_topo(graph)
    aig = Aig()
    sig: dict = {}
    for n in inputs:
        sig[n] = aig.create_pi()
    for n in nx.topological_sort(graph):
        t = _node_type(graph, n)
        if t in ("INPUT", "OUTPUT"):
            continue
        if t == "AND":
            preds = list(graph.predecessors(n))
            if len(preds) != 2:
                raise ValueError(
                    f"AND {n!r} must have two predecessors, got {preds!r}"
                )
            sig[n] = aig.create_and(sig[preds[0]], sig[preds[1]])
        elif t == "NOT":
            preds = list(graph.predecessors(n))
            if len(preds) != 1:
                raise ValueError(
                    f"NOT {n!r} must have one predecessor, got {preds!r}"
                )
            sig[n] = aig.create_not(sig[preds[0]])
        else:
            raise ValueError(f"Unsupported node type {t!r} on node {n!r}")
    for outn in outputs:
        preds = list(graph.predecessors(outn))
        if len(preds) != 1:
            raise ValueError(
                f"OUTPUT {outn!r} must have one predecessor, got {preds!r}"
            )
        aig.create_po(sig[preds[0]])
    return aig


def truth_tables_aigverse(aig: Aig, n_in: int) -> tuple[bytes, ...]:
    """One packed column per PO, minterm m at bit (m % 8) of byte (m // 8)."""
    tables = aigverse_simulate(aig)
    n_rows = 1 << n_in
    nbytes = (n_rows + 7) // 8
    columns: list[bytes] = []
    for tt in tables:
        out = bytearray(nbytes)
        for m in range(n_rows):
            if tt.get_bit(_bit_reverse(m, n_in)):
                out[m // 8] |= 1 << (m % 8)
        columns.append(bytes(out))
    return tuple(columns)


def extract_tt_aigverse(ckt: nx.DiGraph) -> frozenset[bytes]:
    n_in = input_count(ckt)
    aig = nx_to_aigverse(ckt)
    return frozenset(truth_tables_aigverse(aig, n_in))
