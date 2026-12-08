"""Composition root: o único lugar que conhece as implementações concretas."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta

from netmap.application.use_cases import (
    CollectAccessPointSamples,
    GetAccessPointStats,
    GetNetworkSnapshot,
)
from netmap.domain.ports import InternetStatusProvider, TopologyProvider
from netmap.infrastructure.config.network_file import load_network_layout
from netmap.infrastructure.config.settings import DataSource, Settings
from netmap.infrastructure.in_memory_sample_store import InMemorySampleStore
from netmap.infrastructure.simulated.providers import (
    SimulatedInternetStatusProvider,
    SimulatedTopologyProvider,
)
from netmap.infrastructure.system_clock import SystemClock


@dataclass(frozen=True)
class Container:
    get_network_snapshot: GetNetworkSnapshot
    collect_samples: CollectAccessPointSamples
    get_access_point_stats: GetAccessPointStats
    sample_interval_s: float


def build_container(settings: Settings) -> Container:
    clock = SystemClock()

    topology: TopologyProvider
    internet: InternetStatusProvider
    if settings.data_source is DataSource.REAL:
        from netmap.infrastructure.starlink.dish_grpc import StarlinkDishInternetStatusProvider
        from netmap.infrastructure.starlink.router_grpc import StarlinkRouterGrpcReader
        from netmap.infrastructure.starlink.router_topology import StarlinkRouterTopologyProvider

        topology = StarlinkRouterTopologyProvider(
            StarlinkRouterGrpcReader(settings.starlink_router_address),
            dish_ip=settings.starlink_dish_address.split(":")[0],
            dish_is_router=settings.starlink_dish_is_router,
        )
        internet = StarlinkDishInternetStatusProvider(settings.starlink_dish_address, clock)
    else:
        topology = SimulatedTopologyProvider(load_network_layout(settings.network_file))
        internet = SimulatedInternetStatusProvider(clock)

    get_snapshot = GetNetworkSnapshot(
        topology, internet, clock, source_name=settings.data_source.value
    )
    store = InMemorySampleStore(timedelta(hours=settings.stats_retention_hours), clock)
    return Container(
        get_network_snapshot=get_snapshot,
        collect_samples=CollectAccessPointSamples(get_snapshot, store),
        get_access_point_stats=GetAccessPointStats(store),
        sample_interval_s=settings.sample_interval_s,
    )
