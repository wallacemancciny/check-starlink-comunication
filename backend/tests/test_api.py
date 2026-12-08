import time

from fastapi.testclient import TestClient

from netmap.application.use_cases import GetNetworkSnapshot
from netmap.infrastructure.config.settings import DataSource, Settings
from netmap.main import create_app
from netmap.presentation.api.routes import get_snapshot_use_case
from tests.fakes import FakeInternetProvider, FakeTopologyProvider, FixedClock


def simulated_settings() -> Settings:
    # _env_file=None: o teste não pode depender do .env de quem está rodando.
    return Settings(_env_file=None, data_source=DataSource.SIMULATED)


def test_snapshot_endpoint_returns_topology_and_internet():
    app = create_app(simulated_settings())
    app.dependency_overrides[get_snapshot_use_case] = lambda: GetNetworkSnapshot(
        FakeTopologyProvider(), FakeInternetProvider(), FixedClock(), "test"
    )

    body = TestClient(app).get("/api/v1/network/snapshot").json()

    assert body["source"] == "test"
    assert body["internet"]["throughput"]["download_bps"] == 150e6
    assert {n["id"] for n in body["nodes"]} == {"internet", "dish", "r1"}
    assert body["links"][0]["id"] == "dish->internet"


def test_simulated_mode_works_end_to_end():
    body = TestClient(create_app(simulated_settings())).get("/api/v1/network/snapshot").json()
    assert body["source"] == "simulated"
    assert all(link["throughput"] is not None for link in body["links"])
    wifi = [link for link in body["links"] if link["medium"] == "wifi"]
    assert all(link["capacity"] and link["band"] for link in wifi)
    assert any(a["kind"] == "poor_mesh_signal" for a in body["alerts"])


def test_stats_endpoint_reports_each_access_point_after_collecting():
    app = create_app(simulated_settings())
    with TestClient(app) as client:  # o "with" liga o coletor em segundo plano
        body = []
        for _ in range(50):
            body = client.get("/api/v1/network/stats").json()
            if body:
                break
            time.sleep(0.05)

    assert body[0]["kind"] == "dish"
    assert {s["name"] for s in body} >= {"Antena Starlink", "SegundoAndar", "PrimeiroAndar"}
    assert body[0]["peak_download"]["bps"] >= body[0]["average"]["download_bps"]
