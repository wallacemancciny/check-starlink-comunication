from enum import StrEnum
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[4]


class DataSource(StrEnum):
    SIMULATED = "simulated"
    REAL = "real"


class Settings(BaseSettings):
    """Configuração lida de variáveis de ambiente com prefixo NETMAP_ (ou de backend/.env)."""

    model_config = SettingsConfigDict(env_prefix="NETMAP_", env_file=".env", extra="ignore")

    data_source: DataSource = DataSource.SIMULATED
    # Topologia usada só no modo simulado; no modo real ela vem do roteador.
    network_file: Path = BACKEND_ROOT / "network.json"
    starlink_dish_address: str = "192.168.100.1:9200"
    starlink_router_address: str = "192.168.1.1:9000"
    # True quando o roteador é embutido na antena (ex.: Starlink Mini): vira um nó só.
    starlink_dish_is_router: bool = True
    # Estatísticas: uma amostra a cada `sample_interval_s`, guardadas por `stats_retention_hours`.
    sample_interval_s: float = 2.0
    stats_retention_hours: float = 24.0
    cors_origins: list[str] = ["http://localhost:5173"]
