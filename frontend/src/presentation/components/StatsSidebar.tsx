import type { AccessPointStats } from "../../domain/network";
import { formatRate } from "../../domain/format";

interface Props {
  stats: AccessPointStats[];
  openedAt: Date;
  selectedId: string | null;
  onSelect: (id: string) => void;
}

const time = (d: Date) =>
  d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });

function SubTitle({ kind }: { kind: AccessPointStats["kind"] }) {
  const label = kind === "dish" ? "internet via satélite" : kind === "router" ? "roteador" : "nó mesh";
  return <span className="side-kind">{label}</span>;
}

/** Coluna lateral: média e pico de velocidade de cada ponto de acesso. */
export function StatsSidebar({ stats, openedAt, selectedId, onSelect }: Props) {
  return (
    <aside className="sidebar">
      <h2>Velocidade por ponto</h2>
      <p className="muted side-note">
        Desde que a tela abriu ({time(openedAt)}) · tráfego que passa por cada ponto.
        {stats.length === 0 && " Coletando as primeiras amostras…"}
      </p>
      {stats.map((s) => (
        <button key={s.nodeId} type="button"
          className={`side-card${selectedId === s.nodeId ? " selected" : ""}`}
          onClick={() => onSelect(s.nodeId)}>
          <div className="side-head">
            <strong>{s.name}</strong>
            <SubTitle kind={s.kind} />
          </div>
          <div className="side-grid">
            <span className="side-label">Média</span>
            <span className="side-down">↓ {formatRate(s.average.downloadBps)}</span>
            <span className="side-up">↑ {formatRate(s.average.uploadBps)}</span>

            <span className="side-label">Pico</span>
            <span className="side-down peak" title={`às ${time(s.peakDownload.at)}`}>
              ↓ {formatRate(s.peakDownload.bps)}
            </span>
            <span className="side-up peak" title={`às ${time(s.peakUpload.at)}`}>
              ↑ {formatRate(s.peakUpload.bps)}
            </span>
          </div>
          <div className="side-foot muted">
            maior pico ↓ às {time(s.peakDownload.at)}
            {s.averageLinkCapacity && <> · Wi‑Fi médio {formatRate(s.averageLinkCapacity.downloadBps)}</>}
          </div>
        </button>
      ))}
    </aside>
  );
}
