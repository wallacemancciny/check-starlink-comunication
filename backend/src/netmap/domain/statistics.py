"""Estatísticas de velocidade por ponto de acesso (antena, roteador, nós mesh).

A "velocidade" de um ponto é o tráfego que passa por ele: na antena, o da internet;
num nó mesh ou roteador separado, o da ligação dele até quem está acima, que soma
tudo dos aparelhos pendurados nele.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from statistics import fmean

from netmap.domain.entities import NetworkSnapshot, Node, NodeKind, Throughput

ACCESS_POINT_KINDS = (NodeKind.DISH, NodeKind.ROUTER, NodeKind.MESH_NODE)


@dataclass(frozen=True, slots=True)
class ThroughputSample:
    at: datetime
    throughput: Throughput
    # Velocidade do Wi‑Fi da ligação até quem está acima (só para nós mesh).
    link_capacity: Throughput | None = None


@dataclass(frozen=True, slots=True)
class Peak:
    bps: float
    at: datetime


@dataclass(frozen=True, slots=True)
class AccessPointStats:
    node: Node
    sample_count: int
    since: datetime
    average: Throughput
    peak_download: Peak
    peak_upload: Peak
    average_link_capacity: Throughput | None


def access_point_samples(snapshot: NetworkSnapshot) -> list[tuple[Node, ThroughputSample]]:
    """Extrai, de uma fotografia da rede, uma amostra para cada ponto de acesso."""
    result: list[tuple[Node, ThroughputSample]] = []
    for node in snapshot.topology.nodes:
        if node.kind not in ACCESS_POINT_KINDS:
            continue
        if node.kind is NodeKind.DISH:
            sample = ThroughputSample(snapshot.collected_at, snapshot.internet.throughput)
        else:
            uplink = snapshot.topology.link_from(node.id)
            if uplink is None or uplink.throughput is None:
                continue
            sample = ThroughputSample(snapshot.collected_at, uplink.throughput, uplink.capacity)
        result.append((node, sample))
    return result


def summarize(node: Node, samples: list[ThroughputSample]) -> AccessPointStats | None:
    if not samples:
        return None
    top_down = max(samples, key=lambda s: s.throughput.download_bps)
    top_up = max(samples, key=lambda s: s.throughput.upload_bps)
    capacities = [s.link_capacity for s in samples if s.link_capacity is not None]
    return AccessPointStats(
        node=node,
        sample_count=len(samples),
        since=min(s.at for s in samples),
        average=Throughput(
            fmean(s.throughput.download_bps for s in samples),
            fmean(s.throughput.upload_bps for s in samples),
        ),
        peak_download=Peak(top_down.throughput.download_bps, top_down.at),
        peak_upload=Peak(top_up.throughput.upload_bps, top_up.at),
        average_link_capacity=Throughput(
            fmean(c.download_bps for c in capacities), fmean(c.upload_bps for c in capacities)
        )
        if capacities
        else None,
    )
