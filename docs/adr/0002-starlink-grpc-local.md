# 0002 · Ler a Starlink pela API gRPC local com reflexão

**Status:** aceita

## Contexto

Para saber quem está ligado a quem, com tráfego, velocidade do Wi‑Fi e sinal, é preciso
uma fonte que conheça a rede mesh por dentro. Ping e tabela ARP só dizem quem responde,
não o caminho nem a qualidade das ligações.

## Decisão

Usar a API gRPC que a antena (`192.168.100.1:9200`) e o roteador (`192.168.1.1:9000`)
expõem na rede local. A antena é lida com a biblioteca `starlink-grpc-core`; o roteador,
por **reflexão gRPC** (`yagrc`), com o comando `wifi_get_clients`.

## Alternativas

- **Ping + ARP + configuração manual da topologia (`network.json`):** foi a primeira
  versão; não mostrava a topologia real nem as taxas entre os nós.
- **SNMP / APIs de outros fabricantes:** a Starlink não oferece.
- **Copiar os `.proto` para o repositório:** fixaria uma versão que o firmware pode mudar.

## Consequências

- A topologia é montada a partir do `upstream_mac_address` de cada aparelho, sem
  configuração manual, e acompanha mudanças do mesh.
- A API não é documentada oficialmente: campos podem mudar com o firmware. Por isso a
  leitura (gRPC) é separada da montagem (`build_topology`, função pura e testada), e
  comportamentos foram conferidos na prática (o sentido de `rx`/`tx`, o campo `active`).
- O coletor precisa estar na rede de casa; isso motiva o agente separado (SPEC-008).
