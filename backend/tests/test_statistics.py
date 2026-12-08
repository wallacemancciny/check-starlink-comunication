from datetime import timedelta

from netmap.application.use_cases import (
    CollectAccessPointSamples,
    GetAccessPointStats,
    GetNetworkSnapshot,
)
from netmap.domain.entities import Node, NodeKind, Throughput
from netmap.domain.statistics import ThroughputSample, summarize
from netmap.infrastructure.in_memory_sample_store import InMemorySampleStore
from tests.fakes import FIXED_NOW, FakeInternetProvider, FakeTopologyProvider, FixedClock

MESH = Node("m", "SegundoAndar", NodeKind.MESH_NODE)


def sample(minutes: int, down: float, up: float, cap: float | None = None) -> ThroughputSample:
    return ThroughputSample(
        FIXED_NOW + timedelta(minutes=minutes),
        Throughput(down, up),
        Throughput(cap, cap / 2) if cap else None,
    )


def test_summary_has_average_and_highest_peak_with_its_time():
    stats = summarize(MESH, [sample(0, 10, 1, 600), sample(1, 50, 3, 700), sample(2, 30, 8, 500)])

    assert stats.average == Throughput(30, 4)
    assert (stats.peak_download.bps, stats.peak_download.at) == (
        50,
        FIXED_NOW + timedelta(minutes=1),
    )
    assert (stats.peak_upload.bps, stats.peak_upload.at) == (8, FIXED_NOW + timedelta(minutes=2))
    assert stats.average_link_capacity.download_bps == 600
    assert stats.sample_count == 3 and stats.since == FIXED_NOW


def test_summary_of_nothing_is_none():
    assert summarize(MESH, []) is None


async def test_store_drops_samples_older_than_retention():
    store = InMemorySampleStore(timedelta(minutes=5), FixedClock())
    await store.append(MESH, sample(-10, 1, 1))
    await store.append(MESH, sample(0, 2, 2))
    ((_, kept),) = await store.history()
    assert [s.throughput.download_bps for s in kept] == [2]


async def test_collect_then_stats_lists_dish_with_internet_speed():
    store = InMemorySampleStore(timedelta(hours=1), FixedClock())
    snapshot = GetNetworkSnapshot(FakeTopologyProvider(), FakeInternetProvider(), FixedClock(), "t")
    collect = CollectAccessPointSamples(snapshot, store)

    await collect.execute()
    await collect.execute()
    stats = await GetAccessPointStats(store).execute()

    assert [s.node.kind for s in stats] == [NodeKind.DISH, NodeKind.ROUTER]
    assert stats[0].average.download_bps == 150e6
    assert stats[0].sample_count == 2


async def test_stats_since_ignore_older_peaks():
    store = InMemorySampleStore(timedelta(hours=1), FixedClock())
    await store.append(MESH, sample(-10, 900, 90))  # pico antigo, antes de abrir a tela
    await store.append(MESH, sample(0, 20, 2))
    await store.append(MESH, sample(1, 40, 4))

    (stats,) = await GetAccessPointStats(store).execute(since=FIXED_NOW)

    assert stats.peak_download.bps == 40
    assert stats.average.download_bps == 30
    assert stats.sample_count == 2


async def test_stats_since_in_the_future_has_nothing_yet():
    store = InMemorySampleStore(timedelta(hours=1), FixedClock())
    await store.append(MESH, sample(0, 20, 2))
    assert await GetAccessPointStats(store).execute(since=FIXED_NOW + timedelta(hours=1)) == []
