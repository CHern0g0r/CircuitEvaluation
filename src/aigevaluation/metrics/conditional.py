from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence

import networkx as nx

from aigevaluation.metrics.batch import evaluate_batch
from aigevaluation.metrics.functional import FunctionalTarget
from aigevaluation.metrics.types import (
    ConditionEvaluation,
    ConditionalEvaluationReport,
)


def evaluate_conditional_batch(
    generated_by_condition: Mapping[str, Sequence[nx.DiGraph]],
    targets_by_condition: Mapping[str, FunctionalTarget],
    *,
    train_structures: Collection[str] | None = None,
    expected_inputs: int | None = None,
    expected_outputs: int | None = None,
) -> ConditionalEvaluationReport:
    conditions: list[ConditionEvaluation] = []

    for condition, generated in generated_by_condition.items():
        if condition not in targets_by_condition:
            raise KeyError(f"missing target for condition {condition!r}")
        target = targets_by_condition[condition]
        report = evaluate_batch(
            generated,
            targets=[target] * len(generated),
            train_structures=train_structures,
            expected_inputs=expected_inputs,
            expected_outputs=expected_outputs,
        )
        correct_samples = [sample for sample in report.samples if sample.correct is True]
        wrong_signatures = {
            sample.functional_signature
            for sample in report.samples
            if sample.correct is False and sample.functional_signature is not None
        }
        correct_structures = [
            sample.structural_signature
            for sample in correct_samples
            if sample.structural_signature is not None
        ]
        correct_and_counts = {
            sample.and_gate_count
            for sample in correct_samples
            if sample.and_gate_count is not None
        }

        structural_diversity = (
            len(set(correct_structures)) / len(correct_structures)
            if correct_structures
            else None
        )
        implementation_novelty = None
        if train_structures is not None and correct_structures:
            train_structure_set = set(train_structures)
            novel = sum(
                1 for signature in correct_structures if signature not in train_structure_set
            )
            implementation_novelty = novel / len(correct_structures)

        conditions.append(
            ConditionEvaluation(
                condition=condition,
                total=report.total,
                structurally_valid=report.structurally_valid,
                correct=report.correct,
                solved=report.correct > 0,
                structural_diversity_among_correct=structural_diversity,
                implementation_novelty=implementation_novelty,
                off_target_functional_diversity=len(wrong_signatures),
                and_count_diversity_among_correct=len(correct_and_counts),
                samples=report.samples,
            )
        )

    solved = sum(1 for condition in conditions if condition.solved)
    total_conditions = len(conditions)
    return ConditionalEvaluationReport(
        total_conditions=total_conditions,
        solved_conditions=solved,
        problem_solve_rate=solved / total_conditions if total_conditions else 0.0,
        total_samples=sum(condition.total for condition in conditions),
        correct_samples=sum(condition.correct for condition in conditions),
        conditions=tuple(conditions),
    )
