from __future__ import annotations

from collections.abc import Collection, Iterable, Sequence

import networkx as nx

from aigevaluation.metrics.normalize import normalize_graph
from aigevaluation.representation.truth_table import TruthTable, pack_truth_column

FunctionalTarget = nx.DiGraph | TruthTable | str | frozenset[str] | frozenset[bytes]


def functional_signature(graph: nx.DiGraph) -> frozenset[bytes]:
    tt = TruthTable.from_nx(normalize_graph(graph))
    return tt._column_bytes_set()


def target_signature(target: FunctionalTarget) -> frozenset[bytes]:
    if isinstance(target, nx.DiGraph):
        return functional_signature(target)
    if isinstance(target, TruthTable):
        return target._column_bytes_set()
    if isinstance(target, str):
        return TruthTable.from_str(target)._column_bytes_set()
    if isinstance(target, frozenset):
        if not target:
            return frozenset()
        first = next(iter(target))
        if isinstance(first, str):
            return frozenset(pack_truth_column(s) for s in target)
        if isinstance(first, bytes):
            return target
    raise TypeError(f"unsupported target type: {type(target)!r}")


def matches_target(generated: nx.DiGraph, target: FunctionalTarget) -> bool:
    return functional_signature(generated) == target_signature(target)


def functional_uniqueness(signatures: Iterable[frozenset[bytes]]) -> float | None:
    signatures = tuple(signatures)
    if not signatures:
        return None
    return len(set(signatures)) / len(signatures)


def functional_novelty(
    signatures: Iterable[frozenset[bytes]],
    train_functions: Collection[FunctionalTarget],
) -> float | None:
    signatures = tuple(signatures)
    if not signatures:
        return None
    train_signatures = {target_signature(target) for target in train_functions}
    novel = sum(1 for signature in signatures if signature not in train_signatures)
    return novel / len(signatures)


def strict_functional_validity(
    valid: Sequence[bool],
    correct: Sequence[bool],
) -> float | None:
    if len(valid) != len(correct):
        raise ValueError("valid and correct must have the same length")
    if not valid:
        return None
    return sum(1 for is_valid, is_correct in zip(valid, correct) if is_valid and is_correct) / len(valid)


def functional_accuracy_among_valid(
    valid: Sequence[bool],
    correct: Sequence[bool],
) -> float | None:
    if len(valid) != len(correct):
        raise ValueError("valid and correct must have the same length")
    valid_count = sum(valid)
    if valid_count == 0:
        return None
    return sum(1 for is_valid, is_correct in zip(valid, correct) if is_valid and is_correct) / valid_count
