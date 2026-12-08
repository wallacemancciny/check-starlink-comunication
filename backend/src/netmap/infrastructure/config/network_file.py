"""Lê o arquivo network.json, que descreve os nós conhecidos e como estão ligados.

Isso existe porque nenhum equipamento doméstico informa a topologia completa
de forma padronizada: você declara a estrutura, os adaptadores medem o estado.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel

from netmap.domain.entities import Link, LinkMedium, Node, NodeKind


class NodeDeclaration(BaseModel):
    id: str
    name: str
    kind: NodeKind
    ip: str | None = None
    location: str | None = None


class LinkDeclaration(BaseModel):
    source: str
    target: str
    medium: LinkMedium
    # Capacidade nominal estimada, usada só pelo simulador para gerar valores plausíveis.
    nominal_mbps: float = 100.0
    signal_dbm: float | None = None
    # Velocidade do Wi‑Fi (taxa negociada) e banda, para o simulador imitar o roteador real.
    capacity_mbps: float | None = None
    band: str | None = None


class NetworkLayout(BaseModel):
    nodes: list[NodeDeclaration]
    links: list[LinkDeclaration]

    def to_nodes(self) -> list[Node]:
        return [
            Node(id=n.id, name=n.name, kind=n.kind, ip=n.ip, location=n.location)
            for n in self.nodes
        ]

    def to_links(self) -> list[Link]:
        return [
            Link(
                source_id=link.source,
                target_id=link.target,
                medium=link.medium,
                signal_dbm=link.signal_dbm,
                band=link.band,
            )
            for link in self.links
        ]


def load_network_layout(path: Path) -> NetworkLayout:
    return NetworkLayout.model_validate_json(path.read_text(encoding="utf-8"))
