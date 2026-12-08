"""Portas (interfaces) que a camada de aplicação usa e a infraestrutura implementa."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol

from netmap.domain.entities import InternetStatus, NetworkTopology, Node
from netmap.domain.statistics import ThroughputSample


class TopologyProvider(Protocol):
    """Sabe quais nós existem e como estão ligados (com taxas, se conseguir medir)."""

    async def get_topology(self) -> NetworkTopology: ...


class InternetStatusProvider(Protocol):
    """Sabe a taxa de download/upload e a latência da saída para a internet."""

    async def get_internet_status(self) -> InternetStatus: ...


class Clock(Protocol):
    def now(self) -> datetime: ...


class SampleStore(Protocol):
    """Guarda o histórico de amostras de velocidade de cada ponto de acesso."""

    async def append(self, node: Node, sample: ThroughputSample) -> None: ...

    async def history(self) -> list[tuple[Node, list[ThroughputSample]]]: ...
