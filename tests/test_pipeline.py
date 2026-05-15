import pickle
from pathlib import Path
from aigevaluation.metrics.structural import _structural_validity


_DATA_PKL = Path(__file__).resolve().parent / "data.pkl"


def test_pipeline_true():
    with _DATA_PKL.open("rb") as fp:
        circuits = pickle.load(fp)

    for tt, graph in circuits.items():
        assert _structural_validity(graph)
