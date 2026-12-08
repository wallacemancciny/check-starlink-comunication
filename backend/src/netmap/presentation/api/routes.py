from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import RedirectResponse

from netmap.application.use_cases import GetAccessPointStats, GetNetworkSnapshot
from netmap.presentation.api.schemas import AccessPointStatsOut, SnapshotOut

router = APIRouter(prefix="/api/v1")
root_router = APIRouter()


@root_router.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    """A interface fica no frontend (porta 5173); aqui mostramos a documentação da API."""
    return RedirectResponse("/docs")


def get_snapshot_use_case(request: Request) -> GetNetworkSnapshot:
    return request.app.state.container.get_network_snapshot


def get_stats_use_case(request: Request) -> GetAccessPointStats:
    return request.app.state.container.get_access_point_stats


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/network/snapshot", response_model=SnapshotOut)
async def network_snapshot(
    use_case: Annotated[GetNetworkSnapshot, Depends(get_snapshot_use_case)],
) -> SnapshotOut:
    return SnapshotOut.from_domain(await use_case.execute())


@router.get("/network/stats", response_model=list[AccessPointStatsOut])
async def access_point_stats(
    use_case: Annotated[GetAccessPointStats, Depends(get_stats_use_case)],
    since: Annotated[
        datetime | None,
        Query(description="Só amostras a partir deste instante (ISO 8601), ex.: abertura da tela"),
    ] = None,
) -> list[AccessPointStatsOut]:
    return [AccessPointStatsOut.from_domain(s) for s in await use_case.execute(since)]
