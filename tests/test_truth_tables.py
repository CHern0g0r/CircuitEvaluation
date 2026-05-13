from aigevaluation.representation.truth_table import TruthTable
import networkx as nx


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
    assert str(tt) == "0111"
    assert tt == "0111"
    assert tt != "0000"

    tt2 = TruthTable.from_str("0111")
    assert str(tt2) == "0111"
    assert tt2 == "0111"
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
    assert tt == "0111_1000"
    tt1 = TruthTable.from_str("0111_1000")
    assert tt == tt1
