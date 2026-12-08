import type { NetworkLink, NetworkNode } from "../../domain/network";
import { formatRate, formatSignal, usageRatio } from "../../domain/format";
import { QUALITY_COLORS, QUALITY_LABELS, connectionLabel } from "../labels";

interface Props {
  nodes: NetworkNode[];
  links: NetworkLink[];
  selectedId: string | null;
}

// A antena entra na lista porque pode ter o roteador embutido (aparelhos ligados direto nela).
const INFRA = new Set(["dish", "router", "mesh_node"]);

function UsageBar({ link }: { link: NetworkLink }) {
  const ratio = usageRatio(link.throughput?.downloadBps, link.capacity?.downloadBps);
  if (ratio == null) return <span className="muted">—</span>;
  const pct = ratio * 100;
  return (
    <span className="usage" title={`${pct.toFixed(pct < 1 ? 2 : 0)}% da velocidade do Wi‑Fi em uso`}>
      <span className="usage-fill" style={{ width: `${Math.max(pct, 1.5)}%` }} />
    </span>
  );
}

/** Para cada ponto da rede: quem está ligado nele, a que velocidade o Wi‑Fi conversa e quanto está em uso. */
export function DevicesPanel({ nodes, links, selectedId }: Props) {
  const name = (id: string) => nodes.find((n) => n.id === id)?.name ?? id;
  const hasDevices = (id: string) => links.some((l) => l.target === id);
  const points = nodes.filter(
    (n) =>
      INFRA.has(n.kind) &&
      (n.kind !== "dish" || hasDevices(n.id)) &&
      (!selectedId || n.id === selectedId),
  );

  return (
    <section className="devices">
      <p className="legend muted">
        <b>Velocidade do Wi‑Fi</b>: o quanto o ponto e o aparelho conseguem conversar (taxa negociada
        pelo rádio). <b>Uso agora</b>: o que está passando de fato. Se o uso está baixo e a internet
        está lenta, o gargalo não é o Wi‑Fi.
      </p>
      {points.map((point) => {
        const uplink = links.find((l) => l.source === point.id);
        const attached = links
          .filter((l) => l.target === point.id && nodes.find((n) => n.id === l.source)?.kind !== "dish")
          .sort((a, b) => (b.capacity?.downloadBps ?? 0) - (a.capacity?.downloadBps ?? 0));
        return (
          <article key={point.id} className="device-group">
            <header>
              <h3>{point.name}</h3>
              {uplink && (
                <span className="muted">
                  ligado a <b>{name(uplink.target)}</b> por {connectionLabel(uplink)}
                  {uplink.capacity && <> · Wi‑Fi a ↓ {formatRate(uplink.capacity.downloadBps)} ↑ {formatRate(uplink.capacity.uploadBps)}</>}
                  {uplink.signalDbm != null && (
                    <span style={{ color: QUALITY_COLORS[uplink.quality] }}>
                      {" "}· {formatSignal(uplink.signalDbm)} ({QUALITY_LABELS[uplink.quality]})
                    </span>
                  )}
                </span>
              )}
            </header>
            {attached.length === 0 ? (
              <p className="muted">Nenhum aparelho ligado aqui.</p>
            ) : (
              <table>
                <thead>
                  <tr>
                    <th>Aparelho</th>
                    <th>Ligação</th>
                    <th className="num">Sinal</th>
                    <th className="num group-start" colSpan={2}>Velocidade do Wi‑Fi</th>
                    <th className="num group-start" colSpan={2}>Uso agora</th>
                    <th className="group-start">Ocupação</th>
                  </tr>
                </thead>
                <tbody>
                  {attached.map((l) => (
                    <tr key={l.id}>
                      <td className="name" title={name(l.source)}>
                        <span className="q" style={{ background: QUALITY_COLORS[l.quality] }} />
                        {name(l.source)}
                      </td>
                      <td className="muted">{connectionLabel(l)}</td>
                      <td className="num" style={{ color: l.signalDbm != null ? QUALITY_COLORS[l.quality] : undefined }}>
                        {formatSignal(l.signalDbm) || "—"}
                      </td>
                      <td className="num group-start strong">↓ {formatRate(l.capacity?.downloadBps)}</td>
                      <td className="num strong">↑ {formatRate(l.capacity?.uploadBps)}</td>
                      <td className="num group-start">↓ {formatRate(l.throughput?.downloadBps)}</td>
                      <td className="num">↑ {formatRate(l.throughput?.uploadBps)}</td>
                      <td className="group-start"><UsageBar link={l} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </article>
        );
      })}
    </section>
  );
}
