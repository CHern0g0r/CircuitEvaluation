import pickle
from pathlib import Path

import networkx as nx

from aigevaluation.representation.truth_table import TruthTable

_DATA_PKL = Path(__file__).resolve().parent / "data.pkl"


def test_truth_table_aigverse():
    ckt = nx.DiGraph()
    ckt.add_node("i0", type="INPUT")
    ckt.add_node("i1", type="INPUT")
    ckt.add_node("o0", type="OUTPUT")
    ckt.add_node("and", type="AND")
    ckt.add_node("not", type="NOT")
    ckt.add_edge("i0", "and")
    ckt.add_edge("i1", "and")
    ckt.add_edge("and", "not")
    ckt.add_edge("not", "o0")
    tt = TruthTable.from_nx(ckt)
    # i0 MSB, i1 LSB: NOT(i0 & i1) => 1110
    assert str(tt) == "1110"
    assert tt == "1110"
    assert tt != "0000"

    tt2 = TruthTable.from_str("1110")
    assert str(tt2) == "1110"
    assert tt2 == "1110"
    assert tt2 != "0001"
    assert tt == tt2


def test_tt_multioutput():
    ckt = nx.DiGraph()
    ckt.add_node("i0", type="INPUT")
    ckt.add_node("i1", type="INPUT")
    ckt.add_node("o0", type="OUTPUT")
    ckt.add_node("o1", type="OUTPUT")
    ckt.add_node("and", type="AND")
    ckt.add_node("not", type="NOT")
    ckt.add_edge("i0", "and")
    ckt.add_edge("i1", "and")
    ckt.add_edge("and", "not")
    ckt.add_edge("not", "o0")
    ckt.add_edge("and", "o1")
    tt = TruthTable.from_nx(ckt)
    assert tt == "0001_1110"
    tt1 = TruthTable.from_str("0001_1110")
    assert tt == tt1


def test_data_pkl_matches_nx():
    with _DATA_PKL.open("rb") as fp:
        circuits: dict[str, nx.DiGraph] = pickle.load(fp)

    prev = None
    for expected_key, graph in circuits.items():
        tt = TruthTable.from_nx(graph)
        assert tt == expected_key, (
            f"truth table mismatch for key {expected_key!r}: "
            f"got {str(tt)!r} (set of columns must match pickle label)"
        )
        if prev is not None:
            assert prev != tt, "truth tables are not unique"
        prev = tt
