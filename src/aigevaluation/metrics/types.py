from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class NumericSummary:
    count: int
    unique: int
    minimum: float | None
    mean: float | None
    maximum: float | None
    distribution: dict[int, int]


@dataclass(frozen=True)
class SampleEvaluation:
    graph_index: int
    structurally_valid: bool
    functional_signature: frozenset[bytes] | None
    target_signature: frozenset[bytes] | None
    correct: bool | None
    structural_signature: str | None
    and_gate_count: int | None
    depth: int | None
    error: str | None


@dataclass(frozen=True)
class EvaluationReport:
    total: int
    structurally_valid: int
    correct: int
    structural_validity_rate: float
    strict_functional_validity: float | None
    functional_accuracy_among_valid: float | None
    functional_uniqueness: float | None
    functional_novelty: float | None
    structural_uniqueness: float | None
    structural_novelty: float | None
    and_count_summary: NumericSummary | None
    depth_summary: NumericSummary | None
    samples: tuple[SampleEvaluation, ...]


@dataclass(frozen=True)
class ConditionEvaluation:
    condition: str
    total: int
    structurally_valid: int
    correct: int
    solved: bool
    structural_diversity_among_correct: float | None
    implementation_novelty: float | None
    off_target_functional_diversity: int
    and_count_diversity_among_correct: int
    samples: tuple[SampleEvaluation, ...]


@dataclass(frozen=True)
class ConditionalEvaluationReport:
    total_conditions: int
    solved_conditions: int
    problem_solve_rate: float
    total_samples: int
    correct_samples: int
    conditions: tuple[ConditionEvaluation, ...]
