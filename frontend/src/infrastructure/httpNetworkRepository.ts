// Adaptador HTTP: traduz o JSON da API (snake_case) para os modelos do domínio.
import type {
  AccessPointStats,
  NetworkRepository,
  NetworkSnapshot,
  Throughput,
} from "../domain/network";

interface ThroughputDto {
  download_bps: number;
  upload_bps: number;
}

interface SnapshotDto {
  source: string;
  collected_at: string;
  internet: {
    online: boolean;
    throughput: ThroughputDto;
    latency_ms: number | null;
    measured_at: string;
  };
  nodes: Array<{
    id: string;
    name: string;
    kind: NetworkSnapshot["nodes"][number]["kind"];
    ip: string | null;
    location: string | null;
    online: boolean;
    latency_ms: number | null;
  }>;
  links: Array<{
    id: string;
    source: string;
    target: string;
    medium: NetworkSnapshot["links"][number]["medium"];
    throughput: ThroughputDto | null;
    latency_ms: number | null;
    capacity: ThroughputDto | null;
    signal_dbm: number | null;
    band: string | null;
    quality: NetworkSnapshot["links"][number]["quality"];
  }>;
  alerts: Array<{
    kind: NetworkSnapshot["alerts"][number]["kind"];
    title: string;
    message: string;
    node_id: string | null;
  }>;
}

interface PeakDto {
  bps: number;
  at: string;
}

interface AccessPointStatsDto {
  node_id: string;
  name: string;
  kind: AccessPointStats["kind"];
  sample_count: number;
  since: string;
  average: ThroughputDto;
  peak_download: PeakDto;
  peak_upload: PeakDto;
  average_link_capacity: ThroughputDto | null;
}

const toThroughput = (t: ThroughputDto): Throughput => ({
  downloadBps: t.download_bps,
  uploadBps: t.upload_bps,
});

export class HttpNetworkRepository implements NetworkRepository {
  constructor(private readonly baseUrl = "/api/v1") {}

  private async get<T>(path: string, signal?: AbortSignal): Promise<T> {
    const res = await fetch(`${this.baseUrl}${path}`, { signal });
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail ?? `Erro HTTP ${res.status}`);
    }
    return res.json();
  }

  async getAccessPointStats(since?: Date, signal?: AbortSignal): Promise<AccessPointStats[]> {
    const query = since ? `?since=${encodeURIComponent(since.toISOString())}` : "";
    const dtos = await this.get<AccessPointStatsDto[]>(`/network/stats${query}`, signal);
    return dtos.map((d) => ({
      nodeId: d.node_id,
      name: d.name,
      kind: d.kind,
      sampleCount: d.sample_count,
      since: new Date(d.since),
      average: toThroughput(d.average),
      peakDownload: { bps: d.peak_download.bps, at: new Date(d.peak_download.at) },
      peakUpload: { bps: d.peak_upload.bps, at: new Date(d.peak_upload.at) },
      averageLinkCapacity: d.average_link_capacity ? toThroughput(d.average_link_capacity) : null,
    }));
  }

  async getSnapshot(signal?: AbortSignal): Promise<NetworkSnapshot> {
    const dto = await this.get<SnapshotDto>("/network/snapshot", signal);
    return {
      source: dto.source,
      collectedAt: new Date(dto.collected_at),
      internet: {
        online: dto.internet.online,
        throughput: toThroughput(dto.internet.throughput),
        latencyMs: dto.internet.latency_ms,
        measuredAt: new Date(dto.internet.measured_at),
      },
      nodes: dto.nodes.map((n) => ({
        id: n.id,
        name: n.name,
        kind: n.kind,
        ip: n.ip,
        location: n.location,
        online: n.online,
        latencyMs: n.latency_ms,
      })),
      links: dto.links.map((l) => ({
        id: l.id,
        source: l.source,
        target: l.target,
        medium: l.medium,
        throughput: l.throughput ? toThroughput(l.throughput) : null,
        latencyMs: l.latency_ms,
        capacity: l.capacity ? toThroughput(l.capacity) : null,
        signalDbm: l.signal_dbm,
        band: l.band,
        quality: l.quality,
      })),
      alerts: dto.alerts.map((a) => ({
        kind: a.kind,
        title: a.title,
        message: a.message,
        nodeId: a.node_id,
      })),
    };
  }
}
