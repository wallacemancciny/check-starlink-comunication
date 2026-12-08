"""Casos de uso: orquestram as portas do domínio. Não sabem de onde os dados vêm."""

from __future__ import annotations

import asyncio
from dataclasses import replace
from datetime import datetime

from netmap.domain.alerts import detect_alerts
from netmap.domain.entities import (
    InternetStatus,
    Link,
    NetworkSnapshot,
    NetworkTopology,
    NodeKind,
)
from netmap.domain.ports import Clock, InternetStatusProvider, SampleStore, TopologyProvider
from netmap.domain.statistics import (
    ACCESS_POINT_KINDS,
    AccessPointStats,
    access_point_samples,
    summarize,
)


class GetNetworkSnapshot:
    """Monta a fotografia atual da rede.

    A taxa do enlace antena↔internet vem sempre do provedor de internet,
    que é a fonte mais confiável para ela (a própria antena). Como todo o
    tráfego de internet passa pelo cabo antena↔roteador, esse enlace recebe
    a mesma taxa quando a fonte de topologia não a mediu.
    """

    def __init__(
        self,
        topology_provider: TopologyProvider,
        internet_provider: InternetStatusProvider,
        clock: Clock,
        source_name: str,
    ) -> None:
        self._topology_provider = topology_provider
        self._internet_provider = internet_provider
        self._clock = clock
        self._source_name = source_name

    async def execute(self) -> NetworkSnapshot:
        topology, internet = await asyncio.gather(
            self._topology_provider.get_topology(),
            self._internet_provider.get_internet_status(),
        )
        topology = self._apply_internet_to_uplink(topology, internet)
        return NetworkSnapshot(
            topology=topology,
            internet=internet,
            collected_at=self._clock.now(),
            source=self._source_name,
            alerts=detect_alerts(topology, internet),
        )

    @staticmethod
    def _apply_internet_to_uplink(
        topology: NetworkTopology, internet: InternetStatus
    ) -> NetworkTopology:
        uplink = topology.uplink_of(NodeKind.DISH)
        if uplink is None:
            return topology
        dish_lan = set(topology.links_between(NodeKind.DISH, NodeKind.ROUTER))

        def enrich(link: Link) -> Link:
            if link is uplink:
                return replace(link, throughput=internet.throughput, latency_ms=internet.latency_ms)
            if link in dish_lan and link.throughput is None:
                return replace(link, throughput=internet.throughput)
            return link

        links = tuple(enrich(link) for link in topology.links)
        nodes = tuple(
            replace(n, online=internet.online) if n.kind is NodeKind.INTERNET else n
            for n in topology.nodes
        )
        return NetworkTopology(nodes=nodes, links=links)


class CollectAccessPointSamples:
    """Tira uma fotografia da rede e guarda uma amostra de velocidade por ponto de acesso."""

    def __init__(self, get_snapshot: GetNetworkSnapshot, store: SampleStore) -> None:
        self._get_snapshot = get_snapshot
        self._store = store

    async def execute(self) -> None:
        snapshot = await self._get_snapshot.execute()
        for node, sample in access_point_samples(snapshot):
            await self._store.append(node, sample)


class GetAccessPointStats:
    """Média e pico de velocidade de cada ponto de acesso, antena primeiro.

    Com `since`, considera só as amostras a partir desse instante (ex.: quando a
    tela foi aberta); sem ele, usa todo o histórico guardado.
    """

    def __init__(self, store: SampleStore) -> None:
        self._store = store

    async def execute(self, since: datetime | None = None) -> list[AccessPointStats]:
        stats = []
        for node, samples in await self._store.history():
            if since is not None:
                samples = [s for s in samples if s.at >= since]
            if summary := summarize(node, samples):
                stats.append(summary)
        return sorted(stats, key=lambda s: (ACCESS_POINT_KINDS.index(s.node.kind), s.node.name))
