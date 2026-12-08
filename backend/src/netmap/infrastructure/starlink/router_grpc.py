"""Lê a lista de aparelhos (incluindo os nós mesh) do roteador Starlink via gRPC.

O roteador expõe a mesma API gRPC da antena (padrão 192.168.1.1:9000), com
reflexão habilitada; por isso os tipos são carregados em tempo de execução.
"""

from __future__ import annotations

import asyncio
import threading
from dataclasses import dataclass
from typing import Any

from netmap.domain.errors import DataSourceUnavailableError


@dataclass(frozen=True, slots=True)
class RouterClientInfo:
    """Um aparelho visto pelo roteador, já sem os tipos do protobuf."""

    client_id: str
    name: str
    mac: str
    ip: str
    role: str  # CONTROLLER | REPEATER | CLIENT
    interface: str  # ETH | RF_2GHZ | RF_5GHZ ...
    upstream_mac: str
    signal_dbm: float | None
    # Do ponto de vista do aparelho: rx = o que ele recebe (download). Conferido na
    # prática: um download de 50 MB num notebook fez o rx_stats dele subir ~54 MB.
    rx_throughput_mbps: float
    tx_throughput_mbps: float
    rx_rate_mbps: float
    tx_rate_mbps: float


class StarlinkRouterGrpcReader:
    def __init__(self, address: str, timeout_s: float = 5.0) -> None:
        self._address = address
        self._timeout_s = timeout_s
        self._lock = threading.Lock()
        self._stub: Any = None
        self._request_cls: Any = None
        self._client_cls: Any = None

    def _connect(self) -> None:
        try:
            import grpc  # noqa: PLC0415 - dependência opcional
            from yagrc import reflector  # noqa: PLC0415
        except ImportError as exc:
            raise RuntimeError(
                "Modo real requer o extra 'starlink': uv sync --extra starlink"
            ) from exc
        channel = grpc.insecure_channel(self._address)
        client = reflector.GrpcReflectionClient()
        client.load_protocols(channel, symbols=["SpaceX.API.Device.Device"])
        self._stub = client.service_stub_class("SpaceX.API.Device.Device")(channel)
        self._request_cls = client.message_class("SpaceX.API.Device.Request")
        self._client_cls = client.message_class("SpaceX.API.Device.WifiClient")

    def _enum_name(self, enum_name: str, value: int) -> str:
        enum = getattr(self._client_cls, enum_name, None)
        try:
            return enum.Name(value) if enum else str(value)
        except ValueError:
            return str(value)

    def _to_info(self, c: Any) -> RouterClientInfo:
        return RouterClientInfo(
            client_id=str(c.client_id or c.mac_address or c.ip_address),
            name=c.name,
            mac=c.mac_address.lower(),
            ip=c.ip_address,
            role=self._enum_name("Role", c.role),
            interface=self._enum_name("Interface", c.iface),
            upstream_mac=c.upstream_mac_address.lower(),
            signal_dbm=float(c.signal_strength) if c.signal_strength else None,
            rx_throughput_mbps=max(0.0, c.rx_stats.throughput_mbps_last_15s_avg),
            tx_throughput_mbps=max(0.0, c.tx_stats.throughput_mbps_last_15s_avg),
            rx_rate_mbps=max(0.0, c.rx_stats.rate_mbps),
            tx_rate_mbps=max(0.0, c.tx_stats.rate_mbps),
        )

    def _read(self) -> list[RouterClientInfo]:
        try:
            with self._lock:
                if self._stub is None:
                    self._connect()
            response = self._stub.Handle(
                self._request_cls(wifi_get_clients={}), timeout=self._timeout_s
            )
        except RuntimeError:
            raise
        except Exception as exc:  # grpc.RpcError e falhas de reflexão
            with self._lock:
                self._stub = None  # reconecta na próxima leitura
            raise DataSourceUnavailableError(f"Roteador Starlink não respondeu: {exc}") from exc
        return [self._to_info(c) for c in response.wifi_get_clients.clients]

    async def list_clients(self) -> list[RouterClientInfo]:
        return await asyncio.to_thread(self._read)
