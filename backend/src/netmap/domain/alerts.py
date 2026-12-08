"""Regras que transformam o estado da rede em avisos para quem está olhando."""

from __future__ import annotations

from netmap.domain.entities import (
    Alert,
    AlertKind,
    InternetStatus,
    LinkQuality,
    NetworkTopology,
    NodeKind,
)

INFRA_KINDS = {NodeKind.ROUTER, NodeKind.MESH_NODE}


def detect_alerts(topology: NetworkTopology, internet: InternetStatus) -> tuple[Alert, ...]:
    alerts: list[Alert] = []
    if not internet.online:
        alerts.append(
            Alert(AlertKind.INTERNET_OFFLINE, "Sem internet", "A antena não está conectada.")
        )

    for node in topology.nodes:
        if node.kind in INFRA_KINDS and not node.online:
            alerts.append(
                Alert(
                    AlertKind.NODE_OFFLINE,
                    f"{node.name} offline",
                    "Esse ponto não está respondendo.",
                    node.id,
                )
            )

    for link in topology.links:
        node = topology.node(link.source_id)
        if node and node.kind is NodeKind.MESH_NODE and link.quality is LinkQuality.POOR:
            upstream = topology.node(link.target_id)
            upstream_name = upstream.name if upstream else link.target_id
            alerts.append(
                Alert(
                    AlertKind.POOR_MESH_SIGNAL,
                    f"Sinal fraco no nó {node.name}",
                    f"{node.name} está ligado a {upstream_name} com sinal de "
                    f"{link.signal_dbm:.0f} dBm. Aproximar esse nó do ponto a que ele "
                    "se conecta deve melhorar o Wi‑Fi.",
                    node.id,
                )
            )
    return tuple(alerts)
