from datetime import UTC, datetime

from netmap.domain.entities import (
    InternetStatus,
    Link,
    LinkMedium,
    NetworkTopology,
    Node,
    NodeKind,
    Throughput,
)

FIXED_NOW = datetime(2026, 1, 1, tzinfo=UTC)


class FixedClock:
    def now(self) -> datetime:
        return FIXED_NOW


def sample_topology() -> NetworkTopology:
    return NetworkTopology(
        nodes=(
            Node("internet", "Internet", NodeKind.INTERNET),
            Node("dish", "Antena", NodeKind.DISH, ip="192.168.100.1"),
            Node("r1", "Roteador", NodeKind.ROUTER, ip="192.168.1.1"),
        ),
        links=(
            Link("dish", "internet", LinkMedium.SATELLITE),
            Link("r1", "dish", LinkMedium.ETHERNET, throughput=Throughput(10, 1)),
        ),
    )


class FakeTopologyProvider:
    async def get_topology(self) -> NetworkTopology:
        return sample_topology()


class FakeInternetProvider:
    def __init__(self, online: bool = True) -> None:
        self.online = online

    async def get_internet_status(self) -> InternetStatus:
        return InternetStatus(self.online, Throughput(150e6, 15e6), 32.0, FIXED_NOW)
