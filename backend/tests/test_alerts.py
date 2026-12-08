from netmap.domain.alerts import detect_alerts
from netmap.domain.entities import (
    AlertKind,
    InternetStatus,
    Link,
    LinkMedium,
    NetworkTopology,
    Node,
    NodeKind,
    Throughput,
)
from tests.fakes import FIXED_NOW

ONLINE = InternetStatus(True, Throughput(0, 0), 30, FIXED_NOW)


def topology(signal: float) -> NetworkTopology:
    return NetworkTopology(
        nodes=(
            Node("r", "Roteador", NodeKind.ROUTER),
            Node("m", "PrimeiroAndar", NodeKind.MESH_NODE),
        ),
        links=(Link("m", "r", LinkMedium.WIFI, signal_dbm=signal),),
    )


def test_poor_mesh_signal_raises_alert_naming_both_ends():
    (alert,) = detect_alerts(topology(-87), ONLINE)
    assert alert.kind is AlertKind.POOR_MESH_SIGNAL
    assert alert.node_id == "m"
    assert "Roteador" in alert.message and "-87" in alert.message


def test_good_signal_has_no_alert():
    assert detect_alerts(topology(-60), ONLINE) == ()


def test_offline_internet_alerts():
    offline = InternetStatus(False, Throughput(0, 0), None, FIXED_NOW)
    kinds = [a.kind for a in detect_alerts(topology(-60), offline)]
    assert kinds == [AlertKind.INTERNET_OFFLINE]
