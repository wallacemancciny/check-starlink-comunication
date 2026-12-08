"""Contratos HTTP (DTOs). Isolam o formato JSON das entidades do domínio."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from netmap.domain.entities import (
    Alert,
    AlertKind,
    InternetStatus,
    Link,
    LinkMedium,
    LinkQuality,
    NetworkSnapshot,
    Node,
    NodeKind,
    Throughput,
)
from netmap.domain.statistics import AccessPointStats, Peak


class ThroughputOut(BaseModel):
    download_bps: float
    upload_bps: float

    @classmethod
    def from_domain(cls, t: Throughput | None) -> ThroughputOut | None:
        return None if t is None else cls(download_bps=t.download_bps, upload_bps=t.upload_bps)


class NodeOut(BaseModel):
    id: str
    name: str
    kind: NodeKind
    ip: str | None
    location: str | None
    online: bool
    latency_ms: float | None

    @classmethod
    def from_domain(cls, n: Node) -> NodeOut:
        return cls(
            id=n.id,
            name=n.name,
            kind=n.kind,
            ip=n.ip,
            location=n.location,
            online=n.online,
            latency_ms=n.latency_ms,
        )


class LinkOut(BaseModel):
    id: str
    source: str
    target: str
    medium: LinkMedium
    throughput: ThroughputOut | None
    latency_ms: float | None
    capacity: ThroughputOut | None
    signal_dbm: float | None
    band: str | None
    quality: LinkQuality

    @classmethod
    def from_domain(cls, link: Link) -> LinkOut:
        return cls(
            id=link.id,
            source=link.source_id,
            target=link.target_id,
            medium=link.medium,
            throughput=ThroughputOut.from_domain(link.throughput),
            latency_ms=link.latency_ms,
            capacity=ThroughputOut.from_domain(link.capacity),
            signal_dbm=link.signal_dbm,
            band=link.band,
            quality=link.quality,
        )


class InternetOut(BaseModel):
    online: bool
    throughput: ThroughputOut
    latency_ms: float | None
    measured_at: datetime

    @classmethod
    def from_domain(cls, i: InternetStatus) -> InternetOut:
        return cls(
            online=i.online,
            throughput=ThroughputOut.from_domain(i.throughput),
            latency_ms=i.latency_ms,
            measured_at=i.measured_at,
        )


class AlertOut(BaseModel):
    kind: AlertKind
    title: str
    message: str
    node_id: str | None

    @classmethod
    def from_domain(cls, a: Alert) -> AlertOut:
        return cls(kind=a.kind, title=a.title, message=a.message, node_id=a.node_id)


class SnapshotOut(BaseModel):
    source: str
    collected_at: datetime
    internet: InternetOut
    nodes: list[NodeOut]
    links: list[LinkOut]
    alerts: list[AlertOut]

    @classmethod
    def from_domain(cls, s: NetworkSnapshot) -> SnapshotOut:
        return cls(
            source=s.source,
            collected_at=s.collected_at,
            internet=InternetOut.from_domain(s.internet),
            nodes=[NodeOut.from_domain(n) for n in s.topology.nodes],
            links=[LinkOut.from_domain(link) for link in s.topology.links],
            alerts=[AlertOut.from_domain(a) for a in s.alerts],
        )


class PeakOut(BaseModel):
    bps: float
    at: datetime

    @classmethod
    def from_domain(cls, p: Peak) -> PeakOut:
        return cls(bps=p.bps, at=p.at)


class AccessPointStatsOut(BaseModel):
    node_id: str
    name: str
    kind: NodeKind
    sample_count: int
    since: datetime
    average: ThroughputOut
    peak_download: PeakOut
    peak_upload: PeakOut
    average_link_capacity: ThroughputOut | None

    @classmethod
    def from_domain(cls, s: AccessPointStats) -> AccessPointStatsOut:
        return cls(
            node_id=s.node.id,
            name=s.node.name,
            kind=s.node.kind,
            sample_count=s.sample_count,
            since=s.since,
            average=ThroughputOut.from_domain(s.average),
            peak_download=PeakOut.from_domain(s.peak_download),
            peak_upload=PeakOut.from_domain(s.peak_upload),
            average_link_capacity=ThroughputOut.from_domain(s.average_link_capacity),
        )
