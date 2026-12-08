"""Histórico de amostras em memória, com janela de retenção (some ao reiniciar a API)."""

from __future__ import annotations

from collections import deque
from datetime import timedelta

from netmap.domain.entities import Node
from netmap.domain.ports import Clock
from netmap.domain.statistics import ThroughputSample


class InMemorySampleStore:
    def __init__(self, retention: timedelta, clock: Clock) -> None:
        self._retention = retention
        self._clock = clock
        self._nodes: dict[str, Node] = {}
        self._samples: dict[str, deque[ThroughputSample]] = {}

    async def append(self, node: Node, sample: ThroughputSample) -> None:
        self._nodes[node.id] = node  # mantém o nome mais recente
        samples = self._samples.setdefault(node.id, deque())
        samples.append(sample)
        oldest_allowed = self._clock.now() - self._retention
        while samples and samples[0].at < oldest_allowed:
            samples.popleft()

    async def history(self) -> list[tuple[Node, list[ThroughputSample]]]:
        return [(self._nodes[node_id], list(s)) for node_id, s in self._samples.items() if s]
