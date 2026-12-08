import pytest

from netmap.domain.entities import Link, LinkMedium, NetworkTopology, Node, NodeKind, Throughput
from netmap.domain.errors import InvalidTopologyError
from tests.fakes import sample_topology


def test_throughput_rejects_negative_values():
    with pytest.raises(ValueError):
        Throughput(-1, 0)


def test_topology_rejects_link_to_unknown_node():
    with pytest.raises(InvalidTopologyError):
        NetworkTopology(
            nodes=(Node("a", "A", NodeKind.ROUTER),),
            links=(Link("a", "ghost", LinkMedium.WIFI),),
        )


def test_topology_rejects_duplicated_ids():
    with pytest.raises(InvalidTopologyError):
        NetworkTopology(nodes=(Node("a", "A", NodeKind.ROUTER),) * 2, links=())


def test_uplink_of_dish_is_the_satellite_link():
    uplink = sample_topology().uplink_of(NodeKind.DISH)
    assert uplink is not None and uplink.medium is LinkMedium.SATELLITE
