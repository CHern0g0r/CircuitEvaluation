from __future__ import annotations

import networkx as nx
from abc import ABC, abstractmethod


class FunctionalRepresentation(ABC):
    @abstractmethod
    def __eq__(self, other: 'FunctionalRepresentation' | str) -> bool:
        pass

    @abstractmethod
    def from_nx(cls, graph: nx.DiGraph) -> 'FunctionalRepresentation':
        pass

    @abstractmethod
    def from_str(cls, s: str) -> 'FunctionalRepresentation':
        pass

    # @abstractmethod
    # def __hash__(self) -> int:
    #     pass
