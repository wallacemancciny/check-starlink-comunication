"""Entidades do domínio: o que é uma rede, um nó, um enlace e uma medição de taxa.

Esta camada não conhece FastAPI, gRPC, ping nem nada de infraestrutura.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum

from netmap.domain.errors import InvalidTopologyError


class NodeKind(StrEnum):
    INTERNET = "internet"
    DISH = "dish"
    ROUTER = "router"
    MESH_NODE = "mesh_node"
    CLIENT = "client"


class LinkQuality(StrEnum):
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    UNKNOWN = "unknown"


# Faixas usuais de RSSI no Wi‑Fi: acima de -65 dBm é bom, abaixo de -75 dBm é ruim.
GOOD_SIGNAL_DBM = -65.0
POOR_SIGNAL_DBM = -75.0


class LinkMedium(StrEnum):
    SATELLITE = "satellite"
    ETHERNET = "ethernet"
    WIFI = "wifi"


@dataclass(frozen=True, slots=True)
class Throughput:
    """Taxa em bits por segundo, nas duas direções do enlace."""

    download_bps: float
    upload_bps: float

    def __post_init__(self) -> None:
        if self.download_bps < 0 or self.upload_bps < 0:
            raise ValueError("Throughput não pode ser negativo")

    @property
    def total_bps(self) -> float:
        return self.download_bps + self.upload_bps


@dataclass(frozen=True, slots=True)
class Node:
    id: str
    name: str
    kind: NodeKind
    ip: str | None = None
    location: str | None = None
    online: bool = True
    latency_ms: float | None = None


@dataclass(frozen=True, slots=True)
class Link:
    """Enlace entre dois nós, visto do lado `source` (download = dados chegando no source).

    `throughput` é o tráfego que está passando agora; `capacity` é a velocidade
    negociada no enlace (no Wi‑Fi, a taxa PHY entre o ponto de acesso e o aparelho).
    `signal_dbm` e `band` (ex.: "5 GHz") só existem em enlaces sem fio.
    """

    source_id: str
    target_id: str
    medium: LinkMedium
    throughput: Throughput | None = None
    latency_ms: float | None = None
    capacity: Throughput | None = None
    signal_dbm: float | None = None
    band: str | None = None

    @property
    def id(self) -> str:
        return f"{self.source_id}->{self.target_id}"

    @property
    def quality(self) -> LinkQuality:
        if self.medium is not LinkMedium.WIFI:
            return LinkQuality.GOOD
        if self.signal_dbm is None:
            return LinkQuality.UNKNOWN
        if self.signal_dbm >= GOOD_SIGNAL_DBM:
            return LinkQuality.GOOD
        if self.signal_dbm >= POOR_SIGNAL_DBM:
            return LinkQuality.FAIR
        return LinkQuality.POOR


@dataclass(frozen=True, slots=True)
class InternetStatus:
    online: bool
    throughput: Throughput
    latency_ms: float | None
    measured_at: datetime


@dataclass(frozen=True, slots=True)
class NetworkTopology:
    nodes: tuple[Node, ...]
    links: tuple[Link, ...]

    def __post_init__(self) -> None:
        ids = [n.id for n in self.nodes]
        if len(ids) != len(set(ids)):
            raise InvalidTopologyError("IDs de nó duplicados")
        known = set(ids)
        for link in self.links:
            if link.source_id not in known or link.target_id not in known:
                raise InvalidTopologyError(f"Enlace {link.id} referencia nó inexistente")

    def node(self, node_id: str) -> Node | None:
        return next((n for n in self.nodes if n.id == node_id), None)

    def link_from(self, node_id: str) -> Link | None:
        """Ligação que sai do nó para quem está acima dele."""
        return next((link for link in self.links if link.source_id == node_id), None)

    def links_between(self, kind_a: NodeKind, kind_b: NodeKind) -> list[Link]:
        kinds = {n.id: n.kind for n in self.nodes}
        return [
            link
            for link in self.links
            if {kinds[link.source_id], kinds[link.target_id]} == {kind_a, kind_b}
        ]

    def uplink_of(self, kind: NodeKind) -> Link | None:
        """Enlace que liga o primeiro nó do tipo `kind` à internet."""
        internet_ids = {n.id for n in self.nodes if n.kind is NodeKind.INTERNET}
        kind_ids = {n.id for n in self.nodes if n.kind is kind}
        for link in self.links:
            ends = {link.source_id, link.target_id}
            if ends & internet_ids and ends & kind_ids:
                return link
        return None


class AlertKind(StrEnum):
    INTERNET_OFFLINE = "internet_offline"
    POOR_MESH_SIGNAL = "poor_mesh_signal"
    NODE_OFFLINE = "node_offline"


@dataclass(frozen=True, slots=True)
class Alert:
    kind: AlertKind
    title: str
    message: str
    node_id: str | None = None


@dataclass(frozen=True, slots=True)
class NetworkSnapshot:
    """Fotografia da rede em um instante: topologia + estado da internet + alertas."""

    topology: NetworkTopology
    internet: InternetStatus
    collected_at: datetime
    source: str = field(default="unknown")
    alerts: tuple[Alert, ...] = ()
