// Modelos do frontend. Espelham o contrato da API, sem depender de React.

export type NodeKind = "internet" | "dish" | "router" | "mesh_node" | "client";
export type LinkMedium = "satellite" | "ethernet" | "wifi";
export type LinkQuality = "good" | "fair" | "poor" | "unknown";
export type AlertKind = "internet_offline" | "poor_mesh_signal" | "node_offline";

export interface Throughput {
  downloadBps: number;
  uploadBps: number;
}

export interface NetworkNode {
  id: string;
  name: string;
  kind: NodeKind;
  ip: string | null;
  location: string | null;
  online: boolean;
  latencyMs: number | null;
}

export interface NetworkLink {
  id: string;
  source: string;
  target: string;
  medium: LinkMedium;
  throughput: Throughput | null;
  latencyMs: number | null;
  /** Velocidade negociada no enlace: no Wi‑Fi, o quanto o ponto e o aparelho conseguem se falar. */
  capacity: Throughput | null;
  signalDbm: number | null;
  /** Banda do Wi‑Fi, ex.: "5 GHz". Nula em cabo. */
  band: string | null;
  quality: LinkQuality;
}

export interface NetworkAlert {
  kind: AlertKind;
  title: string;
  message: string;
  nodeId: string | null;
}

export interface InternetStatus {
  online: boolean;
  throughput: Throughput;
  latencyMs: number | null;
  measuredAt: Date;
}

export interface NetworkSnapshot {
  source: string;
  collectedAt: Date;
  internet: InternetStatus;
  nodes: NetworkNode[];
  links: NetworkLink[];
  alerts: NetworkAlert[];
}

/** Média e pico de velocidade de um ponto de acesso (antena, roteador ou nó mesh). */
export interface AccessPointStats {
  nodeId: string;
  name: string;
  kind: NodeKind;
  sampleCount: number;
  since: Date;
  average: Throughput;
  peakDownload: { bps: number; at: Date };
  peakUpload: { bps: number; at: Date };
  /** Média da velocidade do Wi‑Fi até quem está acima (só nós mesh). */
  averageLinkCapacity: Throughput | null;
}

export interface NetworkRepository {
  getSnapshot(signal?: AbortSignal): Promise<NetworkSnapshot>;
  /** Média e pico por ponto; com `since`, só a partir desse instante. */
  getAccessPointStats(since?: Date, signal?: AbortSignal): Promise<AccessPointStats[]>;
}
