"""Monta a topologia real a partir do que o roteador Starlink informa.

Cada aparelho diz a qual nó está pendurado (`upstream_mac`); com isso a árvore
Internet → antena → roteador → nós mesh → aparelhos sai sem configuração manual.
"""

from __future__ import annotations

from typing import Protocol

from netmap.domain.entities import (
    Link,
    LinkMedium,
    NetworkTopology,
    Node,
    NodeKind,
    Throughput,
)
from netmap.infrastructure.starlink.router_grpc import RouterClientInfo

MBPS = 1_000_000
INTERNET_ID = "internet"
DISH_ID = "dish"
CONTROLLER_ID = "router"


class RouterClientSource(Protocol):
    async def list_clients(self) -> list[RouterClientInfo]: ...


def _node_id(client: RouterClientInfo, controller_id: str) -> str:
    return controller_id if client.role == "CONTROLLER" else f"dev-{client.client_id}"


def _kind(client: RouterClientInfo) -> NodeKind:
    return {"CONTROLLER": NodeKind.ROUTER, "REPEATER": NodeKind.MESH_NODE}.get(
        client.role, NodeKind.CLIENT
    )


def _medium(client: RouterClientInfo) -> LinkMedium:
    return LinkMedium.ETHERNET if client.interface == "ETH" else LinkMedium.WIFI


def _band(client: RouterClientInfo) -> str | None:
    """RF_2GHZ -> "2.4 GHz", RF_5GHZ / RF_5GHZ_HIGH -> "5 GHz", RF_6GHZ -> "6 GHz"."""
    if not client.interface.startswith("RF_"):
        return None
    if "2GHZ" in client.interface:
        return "2.4 GHz"
    digits = "".join(ch for ch in client.interface.split("GHZ")[0] if ch.isdigit())
    return f"{digits} GHz" if digits else None


def build_topology(
    clients: list[RouterClientInfo], dish_ip: str | None, dish_is_router: bool = True
) -> NetworkTopology:
    """`dish_is_router`: a antena tem o roteador embutido (ex.: Starlink Mini), então
    antena e roteador são um nó só. Com roteador separado, os dois ficam ligados por cabo.
    """
    controller = next((c for c in clients if c.role == "CONTROLLER"), None)
    controller_id = DISH_ID if dish_is_router else CONTROLLER_ID
    nodes = [
        Node(INTERNET_ID, "Internet", NodeKind.INTERNET),
        Node(
            DISH_ID,
            "Antena Starlink",
            NodeKind.DISH,
            ip=dish_ip,
            location="antena + roteador" if dish_is_router else None,
        ),
    ]
    links = [Link(DISH_ID, INTERNET_ID, LinkMedium.SATELLITE)]
    if not dish_is_router:
        nodes.append(
            Node(
                CONTROLLER_ID,
                "Roteador Starlink",
                NodeKind.ROUTER,
                ip=controller.ip if controller and controller.ip else None,
            )
        )
        links.append(Link(CONTROLLER_ID, DISH_ID, LinkMedium.ETHERNET))

    by_mac = {c.mac: _node_id(c, controller_id) for c in clients if c.mac}
    for client in clients:
        if client.role == "CONTROLLER":
            continue
        node_id = _node_id(client, controller_id)
        nodes.append(
            Node(
                node_id,
                client.name or client.ip or client.mac,
                _kind(client),
                ip=client.ip or None,
                # Estar na lista do roteador já significa estar conectado; o campo
                # `active` do roteador oscila e não indica isso.
            )
        )
        is_wifi = _medium(client) is LinkMedium.WIFI
        links.append(
            Link(
                source_id=node_id,
                target_id=by_mac.get(client.upstream_mac, controller_id),
                medium=_medium(client),
                throughput=Throughput(
                    client.rx_throughput_mbps * MBPS, client.tx_throughput_mbps * MBPS
                ),
                capacity=Throughput(client.rx_rate_mbps * MBPS, client.tx_rate_mbps * MBPS)
                if is_wifi and client.rx_rate_mbps
                else None,
                signal_dbm=client.signal_dbm if is_wifi else None,
                band=_band(client) if is_wifi else None,
            )
        )
    return NetworkTopology(nodes=tuple(nodes), links=tuple(links))


class StarlinkRouterTopologyProvider:
    def __init__(
        self, source: RouterClientSource, dish_ip: str | None, dish_is_router: bool = True
    ) -> None:
        self._source = source
        self._dish_ip = dish_ip
        self._dish_is_router = dish_is_router

    async def get_topology(self) -> NetworkTopology:
        clients = await self._source.list_clients()
        return build_topology(clients, self._dish_ip, self._dish_is_router)
