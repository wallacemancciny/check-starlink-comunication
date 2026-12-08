"""Fonte simulada: gera taxas plausíveis para desenvolver a interface sem hardware."""

from __future__ import annotations

import random
from dataclasses import replace

from netmap.domain.entities import (
    InternetStatus,
    NetworkTopology,
    NodeKind,
    Throughput,
)
from netmap.domain.ports import Clock
from netmap.infrastructure.config.network_file import NetworkLayout

MBPS = 1_000_000


class _RandomWalk:
    """Valor que oscila suavemente entre `low` e `high` a cada leitura."""

    def __init__(self, low: float, high: float, rng: random.Random) -> None:
        self._low, self._high, self._rng = low, high, rng
        self._value = rng.uniform(low, high)

    def next(self) -> float:
        step = (self._high - self._low) * 0.15
        self._value = min(self._high, max(self._low, self._value + self._rng.uniform(-step, step)))
        return self._value


class SimulatedTopologyProvider:
    def __init__(self, layout: NetworkLayout, rng: random.Random | None = None) -> None:
        self._layout = layout
        rng = rng or random.Random()
        self._walks = {
            (link.source, link.target): (
                _RandomWalk(0.05 * link.nominal_mbps, 0.8 * link.nominal_mbps, rng),
                _RandomWalk(0.01 * link.nominal_mbps, 0.2 * link.nominal_mbps, rng),
            )
            for link in layout.links
        }
        self._capacity = {
            (link.source, link.target): _RandomWalk(
                0.85 * link.capacity_mbps, link.capacity_mbps, rng
            )
            for link in layout.links
            if link.capacity_mbps
        }
        self._latency = {n.id: _RandomWalk(1, 8, rng) for n in layout.nodes}

    async def get_topology(self) -> NetworkTopology:
        nodes = tuple(
            replace(
                n,
                latency_ms=None
                if n.kind is NodeKind.INTERNET
                else round(self._latency[n.id].next(), 1),
            )
            for n in self._layout.to_nodes()
        )
        links = []
        for link in self._layout.to_links():
            key = (link.source_id, link.target_id)
            down, up = self._walks[key]
            capacity = None
            if key in self._capacity:
                rate = self._capacity[key].next() * MBPS
                capacity = Throughput(rate, rate * 0.8)
            links.append(
                replace(
                    link,
                    throughput=Throughput(down.next() * MBPS, up.next() * MBPS),
                    capacity=capacity,
                )
            )
        return NetworkTopology(nodes=nodes, links=tuple(links))


class SimulatedInternetStatusProvider:
    def __init__(self, clock: Clock, rng: random.Random | None = None) -> None:
        rng = rng or random.Random()
        self._clock = clock
        self._down = _RandomWalk(40 * MBPS, 220 * MBPS, rng)
        self._up = _RandomWalk(5 * MBPS, 25 * MBPS, rng)
        self._latency = _RandomWalk(25, 60, rng)

    async def get_internet_status(self) -> InternetStatus:
        return InternetStatus(
            online=True,
            throughput=Throughput(self._down.next(), self._up.next()),
            latency_ms=round(self._latency.next(), 1),
            measured_at=self._clock.now(),
        )
