from __future__ import annotations

import math
import networkx as nx

from typing import Callable
from aigevaluation.representation.aigverse_utils import extract_tt_aigverse, input_count
from aigevaluation.representation.base import FunctionalRepresentation


def pack_truth_column(s: str) -> bytes:
    """Pack a truth-table column ('0'/'1' per minterm, MSB-first string index = minterm index)."""
    if any(c not in "01" for c in s):
        raise ValueError("column must contain only '0' and '1'")
    n = len(s)
    nbytes = (n + 7) // 8
    out = bytearray(nbytes)
    for m, ch in enumerate(s):
        if ch == "1":
            out[m // 8] |= 1 << (m % 8)
    return bytes(out)


def unpack_truth_column(b: bytes, n_bits: int) -> str:
    """Inverse of pack_truth_column for a fixed number of minterms."""
    return "".join(
        "1" if (b[m // 8] >> (m % 8)) & 1 else "0" for m in range(n_bits)
    )


class TruthTable(FunctionalRepresentation):
    """Boolean function as an unordered set of output columns, each packed as bytes."""

    __slots__ = ("_columns", "_n_minterms")

    def __init__(self, columns: frozenset[bytes] | set[bytes], *, n_minterms: int) -> None:
        self._columns = frozenset(columns)
        self._n_minterms = n_minterms
        expected_len = (n_minterms + 7) // 8
        for col in self._columns:
            if len(col) != expected_len:
                raise ValueError(
                    f"column has length {len(col)}, expected {expected_len} bytes "
                    f"for {n_minterms} minterms"
                )

    @classmethod
    def from_nx(
        cls,
        ckt: nx.DiGraph,
        extractor: Callable[[nx.DiGraph], frozenset[bytes]] = extract_tt_aigverse,
    ) -> TruthTable:
        columns = extractor(ckt)
        n_in = input_count(ckt)
        return cls(columns, n_minterms=1 << n_in)

    @classmethod
    def from_str(cls, s: str) -> TruthTable:
        if any(c not in "01_" for c in s):
            raise ValueError("non-binary character")
        binaries = s.split("_")
        lens = set(len(binary) for binary in binaries)
        if len(lens) != 1:
            raise ValueError("all binaries must have the same length")
        n_minterms = len(binaries[0])

        n = int(math.log2(n_minterms))
        if 2**n != n_minterms:
            raise ValueError("n_in must be a power of 2")

        columns = frozenset(pack_truth_column(binary) for binary in binaries)
        return cls(columns, n_minterms=n_minterms)

    def __str__(self) -> str:
        return "_".join(
            sorted(unpack_truth_column(c, self._n_minterms) for c in self._columns)
        )

    def _column_bytes_set(self) -> frozenset[bytes]:
        """Set of packed output columns (order-independent equality)."""
        return self._columns

    def __eq__(self, other: object) -> bool:
        if isinstance(other, str):
            other = TruthTable.from_str(other)
        if not isinstance(other, TruthTable):
            return NotImplemented
        return (
            self._n_minterms == other._n_minterms
            and self._columns == other._columns
        )
