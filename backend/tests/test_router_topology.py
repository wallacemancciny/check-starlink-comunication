from netmap.domain.entities import LinkMedium, LinkQuality, NodeKind
from netmap.infrastructure.starlink.router_grpc import RouterClientInfo
from netmap.infrastructure.starlink.router_topology import build_topology

CONTROLLER_MAC = "02:00:00:00:00:01"
MESH_2F_MAC = "02:00:00:00:00:02"


def client(**kw) -> RouterClientInfo:
    base = dict(
        client_id="x",
        name="",
        mac="",
        ip="",
        role="CLIENT",
        interface="RF_5GHZ",
        upstream_mac=CONTROLLER_MAC,
        signal_dbm=-60.0,
        rx_throughput_mbps=0.0,
        tx_throughput_mbps=0.0,
        rx_rate_mbps=0.0,
        tx_rate_mbps=0.0,
    )
    return RouterClientInfo(**{**base, **kw})


def sample():
    return [
        client(
            client_id="c",
            name="Controller",
            mac=CONTROLLER_MAC,
            role="CONTROLLER",
            interface="ETH",
            upstream_mac="",
        ),
        client(
            client_id="2f",
            name="SegundoAndar",
            mac=MESH_2F_MAC,
            ip="192.168.1.35",
            role="REPEATER",
            signal_dbm=-66,
            rx_throughput_mbps=2.6,
            tx_throughput_mbps=0.5,
            rx_rate_mbps=650,
            tx_rate_mbps=520,
        ),
        client(
            client_id="1f",
            name="PrimeiroAndar",
            mac="02:00:00:00:00:03",
            role="REPEATER",
            upstream_mac=MESH_2F_MAC,
            signal_dbm=-87,
        ),
        client(client_id="p", name="iPhone", ip="192.168.1.28", upstream_mac=MESH_2F_MAC),
        client(client_id="tv", ip="192.168.1.46", interface="ETH"),
    ]


def link_from(topology, node_id):
    return next(link for link in topology.links if link.source_id == node_id)


def test_dish_with_builtin_router_is_a_single_node():
    t = build_topology(sample(), dish_ip="192.168.100.1")
    assert t.node("router") is None
    assert link_from(t, "dish").target_id == "internet"
    assert link_from(t, "dev-2f").target_id == "dish"


def test_separate_router_is_wired_to_the_dish():
    t = build_topology(sample(), dish_ip="192.168.100.1", dish_is_router=False)
    assert t.node("router").kind is NodeKind.ROUTER
    assert link_from(t, "router").target_id == "dish"
    assert link_from(t, "dev-2f").target_id == "router"


def test_each_device_hangs_on_its_real_upstream():
    t = build_topology(sample(), dish_ip=None)
    assert link_from(t, "dev-2f").target_id == "dish"
    # Nó mesh ligado a outro nó mesh (e não ao roteador) aparece assim no grafo.
    assert link_from(t, "dev-1f").target_id == "dev-2f"
    assert link_from(t, "dev-p").target_id == "dev-2f"


def test_mesh_link_carries_traffic_capacity_and_signal():
    link = link_from(build_topology(sample(), dish_ip=None), "dev-2f")
    assert link.throughput.download_bps == 2.6e6
    assert link.capacity.download_bps == 650e6
    assert link.signal_dbm == -66
    assert link.quality is LinkQuality.FAIR


def test_wired_device_has_no_signal_and_unnamed_uses_ip():
    t = build_topology(sample(), dish_ip=None)
    assert link_from(t, "dev-tv").medium is LinkMedium.ETHERNET
    assert link_from(t, "dev-tv").signal_dbm is None
    assert t.node("dev-tv").name == "192.168.1.46"


def test_unknown_upstream_falls_back_to_the_router_node():
    t = build_topology(sample() + [client(client_id="z", upstream_mac="aa:bb")], dish_ip=None)
    assert link_from(t, "dev-z").target_id == "dish"


def test_wifi_band_comes_from_the_radio_interface():
    devices = sample() + [client(client_id="old", interface="RF_2GHZ")]
    t = build_topology(devices, dish_ip=None)
    assert link_from(t, "dev-p").band == "5 GHz"
    assert link_from(t, "dev-old").band == "2.4 GHz"
    assert link_from(t, "dev-tv").band is None
