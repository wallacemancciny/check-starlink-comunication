# NetMap · mapa da rede Starlink de casa

[![CI](https://github.com/wallacemancciny/check-starlink-comunication/actions/workflows/ci.yml/badge.svg)](https://github.com/wallacemancciny/check-starlink-comunication/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)

Mostra, ao vivo, **quem está ligado a quem** numa rede doméstica Starlink com Wi‑Fi
mesh: a antena, os nós mesh e cada aparelho, com o tráfego, a velocidade do Wi‑Fi e
o sinal de cada ligação. Avisa quando um nó mesh está com sinal fraco.

![Visão geral](docs/images/overview.png)

> Os prints usam o **modo simulado**, que tem a mesma estrutura de uma rede real
> (antena com roteador embutido + dois nós mesh), para não expor aparelhos de uma casa real.

Além de ser útil, este repositório é um **caso de estudo de engenharia**: começa como
um MVP pequeno e bem arquitetado e evolui, spec a spec, por todos os pilares que o
mercado cobra (persistência, mensageria, processamento assíncrono, observabilidade,
segurança, CI/CD, nuvem...). Veja o [roadmap](docs/roadmap.md).

---

## O que ele mostra

| | |
|---|---|
| **Topologia real** | Antena → nós mesh → aparelhos, montada a partir do que o próprio roteador informa. Se um nó trocar de caminho, a tela acompanha. |
| **Dados nas linhas** | Em cada ligação: uso agora (↓/↑), velocidade do Wi‑Fi negociada, banda (2,4/5 GHz) e sinal em dBm. |
| **Qualidade do sinal** | Linha branca (bom, ≥ -65 dBm), amarela (médio) ou âmbar (fraco, < -75 dBm). |
| **Alertas** | "Sinal fraco no nó X", internet offline, nó sem resposta. |
| **Velocidade por ponto** | Coluna lateral com **média e maior pico** de cada ponto (antena e nós mesh) desde que a tela foi aberta. |
| **Quem está em cada ponto** | Tabela por ponto separando **velocidade do Wi‑Fi** (o quanto o rádio consegue) de **uso agora** (o que passa de fato), com barra de ocupação. |

<table>
  <tr>
    <td><img src="docs/images/selected-node.png" alt="Nó selecionado" /></td>
    <td><img src="docs/images/devices.png" alt="Aparelhos por ponto" /></td>
  </tr>
  <tr>
    <td align="center"><sub>Clique num ponto para destacá-lo e filtrar os aparelhos</sub></td>
    <td align="center"><sub>Velocidade do Wi‑Fi × uso real, por aparelho</sub></td>
  </tr>
</table>

<details>
<summary>Página inteira</summary>

![Página inteira](docs/images/full-page.png)

</details>

---

## Como os dados reais são obtidos

A antena e o roteador Starlink expõem uma **API gRPC na rede local**, com reflexão
habilitada (os tipos são descobertos em tempo de execução, sem `.proto` versionado aqui).

| Dado | Fonte |
|---|---|
| Download, upload e latência da internet | antena, `192.168.100.1:9200` → `get_status` |
| Quem está ligado a quem | roteador, `192.168.1.1:9000` → `wifi_get_clients`, campo `upstream_mac_address` |
| Uso de cada ligação | `rx/tx_stats.throughput_mbps_last_15s_avg` |
| Velocidade do Wi‑Fi e banda | `rx/tx_stats.rate_mbps` e `iface` |
| Sinal | `signal_strength` (dBm) |

Detalhes que foram **verificados na prática**, não supostos:

- `rx` é o que o **aparelho recebe** (download): um download de 50 MB num notebook
  fez o `rx_stats.bytes` dele subir ~54 MB.
- O campo `active` do roteador oscila em aparelhos conectados há horas, então não é
  usado para dizer se algo está online; estar na lista já significa estar conectado.
- Num kit com roteador embutido na antena (ex.: Starlink Mini), antena e roteador são
  um nó só (`NETMAP_STARLINK_DISH_IS_ROUTER=true`, o padrão).

As taxas mostradas são **tráfego passando agora**, não a velocidade máxima do plano.

---

## Arquitetura

Backend em **Clean Architecture**: a regra de dependência aponta sempre para dentro.
Trocar a fonte de dados (simulador → equipamento real → outro fabricante) não mexe
no domínio, nos casos de uso nem na API.

```mermaid
flowchart LR
    subgraph presentation["presentation (FastAPI)"]
        routes["rotas /api/v1"]
        collector["coletor em segundo plano"]
    end
    subgraph application["application"]
        uc1["GetNetworkSnapshot"]
        uc2["CollectAccessPointSamples"]
        uc3["GetAccessPointStats"]
    end
    subgraph domain["domain (sem dependências)"]
        ent["entidades: Node, Link, Throughput"]
        rules["regras: qualidade do sinal, alertas, estatísticas"]
        ports["portas: TopologyProvider, InternetStatusProvider, SampleStore"]
    end
    subgraph infrastructure["infrastructure"]
        dish["antena Starlink (gRPC)"]
        router["roteador Starlink (gRPC + reflexão)"]
        sim["simulador"]
        mem["histórico em memória"]
    end

    routes --> uc1 & uc3
    collector --> uc2
    uc1 & uc2 & uc3 --> ports
    dish & router & sim & mem -. implementam .-> ports
```

```
backend/src/netmap/
├── domain/            # entidades, regras (sinal, alertas, estatísticas) e portas
├── application/       # casos de uso
├── infrastructure/    # adaptadores: Starlink gRPC, simulador, memória, configuração
├── presentation/      # FastAPI (rotas, DTOs, erros) e o coletor em segundo plano
├── container.py       # composition root: escolhe as implementações
└── main.py

frontend/src/
├── domain/            # tipos e formatação
├── infrastructure/    # cliente HTTP (traduz o JSON da API)
├── application/       # hooks de consulta periódica
└── presentation/      # cena isométrica (SVG), coluna lateral, tabelas
```

Decisões registradas em [docs/adr](docs/adr).

---

## Rodando

Pré-requisitos: [uv](https://docs.astral.sh/uv/) (`brew install uv`) e Node 20+.

```bash
./dev.sh
```

Abra **http://localhost:5173**. A API fica em http://localhost:8000 (documentação em `/docs`).

Por padrão roda com **dados simulados**. Para a sua rede de verdade (o computador
precisa estar na rede Starlink):

```bash
cd backend
uv sync --extra starlink
cp .env.example .env     # troque para NETMAP_DATA_SOURCE=real
```

| Variável | Padrão | Para quê |
|---|---|---|
| `NETMAP_DATA_SOURCE` | `simulated` | `simulated` ou `real` |
| `NETMAP_STARLINK_DISH_ADDRESS` | `192.168.100.1:9200` | gRPC da antena |
| `NETMAP_STARLINK_ROUTER_ADDRESS` | `192.168.1.1:9000` | gRPC do roteador |
| `NETMAP_STARLINK_DISH_IS_ROUTER` | `true` | roteador embutido na antena (um nó só) |
| `NETMAP_SAMPLE_INTERVAL_S` | `2` | intervalo do coletor |
| `NETMAP_STATS_RETENTION_HOURS` | `24` | quanto histórico fica em memória |

## API

| Método | Rota | Retorno |
|---|---|---|
| `GET` | `/api/v1/network/snapshot` | nós, ligações (uso, velocidade do Wi‑Fi, sinal, qualidade), alertas e internet |
| `GET` | `/api/v1/network/stats?since=` | média e pico de cada ponto de acesso a partir de `since` |
| `GET` | `/api/v1/health` | verificação de saúde |

## Testes

```bash
cd backend && uv run pytest && uv run ruff check src tests
cd frontend && npm run build
```

Os testes não dependem de equipamento nem do `.env` local: a montagem da topologia a
partir do roteador é uma função pura testada com dados de exemplo.

---

## Próximos passos

O [roadmap](docs/roadmap.md) organiza a evolução por pilares, cada um com uma spec
em [docs/specs](docs/specs): banco de dados e histórico permanente, mensageria,
workers assíncronos, tempo real, observabilidade, segurança, containers, CI/CD,
nuvem com IaC, notificações e mais.
