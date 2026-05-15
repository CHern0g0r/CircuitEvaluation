from __future__ import annotations

from collections.abc import Collection, Sequence

import networkx as nx

from aigevaluation.metrics.functional import (
    FunctionalTarget,
    functional_novelty,
    functional_signature,
    functional_uniqueness,
    target_signature,
)
from aigevaluation.metrics.size import and_gate_count, depth, numeric_summary
from aigevaluation.metrics.structural import structural_signature, structural_validity
from aigevaluation.metrics.types import EvaluationReport, SampleEvaluation


def evaluate_batch(
    generated: Sequence[nx.DiGraph],
    *,
    targets: Sequence[FunctionalTarget] | None = None,
    train_functions: Collection[FunctionalTarget] | None = None,
    train_structures: Collection[str] | None = None,
    expected_inputs: int | None = None,
    expected_outputs: int | None = None,
) -> EvaluationReport:
    if targets is not None and len(targets) != len(generated):
        raise ValueError("targets must have the same length as generated")

    target_signatures = (
        tuple(target_signature(target) for target in targets)
        if targets is not None
        else None
    )

    samples: list[SampleEvaluation] = []
    for index, graph in enumerate(generated):
        validation = structural_validity(
            graph,
            expected_inputs=expected_inputs,
            expected_outputs=expected_outputs,
        )
        func_sig = None
        struct_sig = None
        size = None
        graph_depth = None
        correct = None
        error = None
        target_sig = target_signatures[index] if target_signatures is not None else None

        if validation.ok:
            try:
                func_sig = functional_signature(graph)
                struct_sig = structural_signature(graph)
                size = and_gate_count(graph)
                graph_depth = depth(graph)
                if target_sig is not None:
                    correct = func_sig == target_sig
            except Exception as exc:  # pragma: no cover - defensive batch behavior
                error = str(exc)
                if target_sig is not None:
                    correct = False
        else:
            error = "; ".join(validation.errors)
            if target_sig is not None:
                correct = False

        samples.append(
            SampleEvaluation(
                graph_index=index,
                structurally_valid=validation.ok,
                functional_signature=func_sig,
                target_signature=target_sig,
                correct=correct,
                structural_signature=struct_sig,
                and_gate_count=size,
                depth=graph_depth,
                error=error,
            )
        )

    total = len(samples)
    valid_samples = [sample for sample in samples if sample.structurally_valid]
    valid_functional_signatures = [
        sample.functional_signature
        for sample in valid_samples
        if sample.functional_signature is not None
    ]
    valid_structural_signatures = [
        sample.structural_signature
        for sample in valid_samples
        if sample.structural_signature is not None
    ]
    correct_count = sum(1 for sample in samples if sample.correct is True)

    has_targets = targets is not None
    valid_count = len(valid_samples)
    structural_validity_rate = valid_count / total if total else 0.0
    strict_functional_validity = correct_count / total if has_targets and total else None
    functional_accuracy_among_valid = (
        correct_count / valid_count
        if has_targets and valid_count
        else None
    )

    train_structure_set = set(train_structures or ())
    structural_novelty = None
    if train_structures is not None and valid_structural_signatures:
        novel = sum(
            1
            for signature in valid_structural_signatures
            if signature not in train_structure_set
        )
        structural_novelty = novel / len(valid_structural_signatures)

    return EvaluationReport(
        total=total,
        structurally_valid=valid_count,
        correct=correct_count,
        structural_validity_rate=structural_validity_rate,
        strict_functional_validity=strict_functional_validity,
        functional_accuracy_among_valid=functional_accuracy_among_valid,
        functional_uniqueness=functional_uniqueness(valid_functional_signatures),
        functional_novelty=(
            functional_novelty(valid_functional_signatures, train_functions)
            if train_functions is not None
            else None
        ),
        structural_uniqueness=(
            len(set(valid_structural_signatures)) / len(valid_structural_signatures)
            if valid_structural_signatures
            else None
        ),
        structural_novelty=structural_novelty,
        and_count_summary=numeric_summary(
            sample.and_gate_count
            for sample in valid_samples
            if sample.and_gate_count is not None
        ),
        depth_summary=numeric_summary(
            sample.depth for sample in valid_samples if sample.depth is not None
        ),
        samples=tuple(samples),
    )
