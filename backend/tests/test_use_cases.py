from netmap.application.use_cases import GetNetworkSnapshot
from netmap.domain.entities import NodeKind
from tests.fakes import FIXED_NOW, FakeInternetProvider, FakeTopologyProvider, FixedClock


def make_use_case(online: bool = True) -> GetNetworkSnapshot:
    return GetNetworkSnapshot(
        FakeTopologyProvider(), FakeInternetProvider(online), FixedClock(), "test"
    )


async def test_snapshot_puts_internet_rate_on_dish_uplink():
    snapshot = await make_use_case().execute()

    uplink = snapshot.topology.uplink_of(NodeKind.DISH)
    assert uplink.throughput.download_bps == 150e6
    assert uplink.latency_ms == 32.0
    assert snapshot.collected_at == FIXED_NOW


async def test_snapshot_keeps_other_links_untouched():
    snapshot = await make_use_case().execute()
    lan = next(link for link in snapshot.topology.links if link.source_id == "r1")
    assert lan.throughput.download_bps == 10


async def test_internet_node_reflects_online_state():
    snapshot = await make_use_case(online=False).execute()
    assert snapshot.topology.node("internet").online is False
