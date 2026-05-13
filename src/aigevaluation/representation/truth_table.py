import math
import networkx as nx

from typing import Callable
from aigevaluation.representation.aigverse_utils import extract_tt_aigverse
from aigverse.utils import TruthTable as AigverseTruthTable


class TruthTable:
    def __init__(self, tt):
        self.tt = tt

    @classmethod
    def from_nx(cls,
                ckt: nx.DiGraph,
                extractor: Callable = extract_tt_aigverse
                ) -> 'TruthTable':
        tt = extractor(ckt)
        return cls(tt)

    @classmethod
    def from_str(cls, s: str) -> 'TruthTable':
        if any(c not in "01_" for c in s):
            raise ValueError("non-binary character")
        binaries = s.split('_')
        lens = set(len(binary) for binary in binaries)
        if len(lens) != 1:
            raise ValueError("all binaries must have the same length")
        n_in = len(binaries[0])

        n = int(math.log2(n_in))
        if 2**n != n_in:
            print(n, n_in)
            raise ValueError("n_in must be a power of 2")

        tt = set()
        for binary in binaries:
            _tt = AigverseTruthTable(n)
            _tt.create_from_binary_string(binary)
            tt.add(_tt)

        return cls(tt)

    def __str__(self) -> str:
        return '_'.join(sorted(self._iter_bitstrings()))

    def _iter_bitstrings(self) -> list[str]:
        """Output columns as '0'/'1' strings"""
        out: list[str] = []
        for x in self.tt:
            if isinstance(x, str):
                out.append(x)
            else:
                out.append(x.to_binary())
        return out

    def _bitstring_set(self) -> frozenset[str]:
        """Set of output column bitstrings (order-independent equality)."""
        return frozenset(self._iter_bitstrings())

    def __eq__(self, other: object) -> bool:
        if isinstance(other, str):
            other = TruthTable.from_str(other)
        if not isinstance(other, TruthTable):
            return NotImplemented
        return self._bitstring_set() == other._bitstring_set()
