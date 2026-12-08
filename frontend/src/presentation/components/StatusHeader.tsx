import type { InternetSample } from "../../application/useNetworkSnapshot";
import type { InternetStatus } from "../../domain/network";
import { formatLatency, formatRate } from "../../domain/format";

const W = 160;
const H = 36;

function sparkPath(values: number[], max: number): string {
  if (values.length < 2) return "";
  const step = W / (values.length - 1);
  return values
    .map((v, i) => `${i ? "L" : "M"}${(i * step).toFixed(1)},${(H - (v / max) * (H - 4)).toFixed(1)}`)
    .join(" ");
}

interface Props {
  internet: InternetStatus;
  history: InternetSample[];
  source: string;
  collectedAt: Date;
}

export function StatusHeader({ internet, history, source, collectedAt }: Props) {
  const max = Math.max(1, ...history.map((s) => Math.max(s.downloadBps, s.uploadBps)));
  return (
    <header className="status">
      <div>
        <h1 className={internet.online ? "online" : "offline"}>
          {internet.online ? "Online" : "Offline"} <span className="dot" />
        </h1>
        <p className="muted">
          {source === "real" ? "dados reais" : "dados simulados"} · atualizado{" "}
          {collectedAt.toLocaleTimeString()}
        </p>
      </div>
      <div className="metrics">
        <div>
          <span className="label">Download</span>
          <strong>{formatRate(internet.throughput.downloadBps)}</strong>
        </div>
        <div>
          <span className="label">Upload</span>
          <strong>{formatRate(internet.throughput.uploadBps)}</strong>
        </div>
        <div>
          <span className="label">Latência</span>
          <strong>{formatLatency(internet.latencyMs)}</strong>
        </div>
        <svg className="spark" viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" aria-label="Histórico de tráfego">
          <path d={sparkPath(history.map((s) => s.downloadBps), max)} className="spark-down" />
          <path d={sparkPath(history.map((s) => s.uploadBps), max)} className="spark-up" />
        </svg>
      </div>
    </header>
  );
}
