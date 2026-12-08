"""Lê taxa de download/upload e latência direto da antena Starlink via gRPC.

A antena expõe uma API gRPC na rede local (padrão 192.168.100.1:9200).
Usamos a biblioteca `starlink-grpc-core` (instale com `uv sync --extra starlink`).
"""

from __future__ import annotations

import asyncio
from typing import Any

from netmap.domain.entities import InternetStatus, Throughput
from netmap.domain.errors import DataSourceUnavailableError
from netmap.domain.ports import Clock


class StarlinkDishInternetStatusProvider:
    def __init__(self, address: str, clock: Clock) -> None:
        try:
            import starlink_grpc  # noqa: PLC0415 - dependência opcional
        except ImportError as exc:
            raise RuntimeError(
                "Modo real requer o extra 'starlink': uv sync --extra starlink"
            ) from exc
        self._grpc = starlink_grpc
        self._context = starlink_grpc.ChannelContext(target=address)
        self._clock = clock

    def _read_status(self) -> dict[str, Any]:
        try:
            # O número de grupos devolvidos varia entre versões da biblioteca;
            # o status geral é sempre o primeiro.
            result = self._grpc.status_data(context=self._context)
        except self._grpc.GrpcError as exc:
            raise DataSourceUnavailableError(f"Antena Starlink não respondeu: {exc}") from exc
        return result[0]

    async def get_internet_status(self) -> InternetStatus:
        status = await asyncio.to_thread(self._read_status)
        return InternetStatus(
            online=status.get("state") == "CONNECTED",
            throughput=Throughput(
                download_bps=float(status.get("downlink_throughput_bps") or 0.0),
                upload_bps=float(status.get("uplink_throughput_bps") or 0.0),
            ),
            latency_ms=status.get("pop_ping_latency_ms"),
            measured_at=self._clock.now(),
        )
