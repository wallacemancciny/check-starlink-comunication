import { useMemo } from "react";
import type { InternetStatus, NetworkLink, NetworkNode } from "../../domain/network";
import { formatLatency, formatRate, formatSignal } from "../../domain/format";
import { QUALITY_COLORS, connectionLabel } from "../labels";
import {
  AXIS_X,
  AXIS_Y,
  add,
  computeSceneLayout,
  project,
  scale,
  type PlacedLink,
  type Vec,
} from "../scene/isoLayout";

const BEAM_HEIGHT = 190;
const DISH_HEIGHT = 58;

interface Props {
  nodes: NetworkNode[];
  links: NetworkLink[];
  internet: InternetStatus;
  selectedId: string | null;
  onSelect: (id: string | null) => void;
}

const up = (p: Vec, h: number): Vec => ({ x: p.x, y: p.y - h });
const pts = (list: Vec[]) => list.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
const pathD = (list: Vec[]) =>
  list.map((p, i) => `${i ? "L" : "M"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");

/** Quanto mais tráfego, mais rápido o pulso de luz corre pela linha. */
function flowSeconds(link: NetworkLink): number | null {
  const mbps = link.throughput ? (link.throughput.downloadBps + link.throughput.uploadBps) / 1e6 : 0;
  if (mbps < 0.01) return null;
  return Math.max(0.5, 3.5 - Math.log10(mbps + 1) * 1.3);
}

/** Painel em pé (roteador / nó mesh), desenhado a partir do ponto em que toca o chão. */
function Panel({ base, width, height, main }: { base: Vec; width: number; height: number; main: boolean }) {
  const half = scale(AXIS_Y, width / 2);
  const depth = scale(AXIS_X, -0.14);
  const bl = add(base, scale(half, -1));
  const br = add(base, half);
  const front = [bl, br, up(br, height), up(bl, height)];
  const top = [up(bl, height), up(br, height), up(add(br, depth), height), up(add(bl, depth), height)];
  const side = [br, add(br, depth), up(add(br, depth), height), up(br, height)];
  const logo = up(base, height / 2);
  return (
    <g filter="url(#soft-glow)">
      <polygon points={pts(side)} fill="#8b929b" />
      <polygon points={pts(top)} fill="#f1f5f9" />
      <polygon points={pts(front)} fill={main ? "url(#panel-main)" : "url(#panel)"} />
      <ellipse cx={logo.x} cy={logo.y} rx={main ? 7 : 6} ry={main ? 7 : 6} fill="none" stroke="#c4cad2" strokeWidth={1.4} />
    </g>
  );
}

/** Antena: placa inclinada sobre um mastro. */
function Dish({ base }: { base: Vec }) {
  const c = up(base, DISH_HEIGHT);
  const x = scale(AXIS_X, 0.62);
  const y = scale(AXIS_Y, 0.8);
  const tilt = 20;
  const plate = [
    up(add(c, add(scale(x, -1), scale(y, -1))), tilt),
    add(c, add(x, scale(y, -1))),
    add(c, add(x, y)),
    up(add(c, add(scale(x, -1), y)), tilt),
  ];
  const edge = plate.map((p) => ({ x: p.x, y: p.y + 6 }));
  return (
    <g filter="url(#soft-glow)">
      <line x1={base.x} y1={base.y} x2={c.x} y2={c.y} stroke="#9ca3af" strokeWidth={4} />
      <polygon points={pts(edge)} fill="#7c838c" />
      <polygon points={pts(plate)} fill="url(#plate)" />
    </g>
  );
}

function LinkLight({ placed, thin }: { placed: PlacedLink; thin?: boolean }) {
  const d = pathD(placed.path.map((g) => project(g)));
  const color = placed.link.medium === "wifi" ? QUALITY_COLORS[placed.link.quality] : QUALITY_COLORS.good;
  const seconds = flowSeconds(placed.link);
  if (thin) {
    return <path d={d} stroke={color} strokeOpacity={0.45} strokeWidth={1.2} fill="none" />;
  }
  return (
    <g>
      <path d={d} stroke={color} strokeOpacity={0.35} strokeWidth={9} fill="none" filter="url(#line-glow)" strokeLinejoin="round" />
      <path d={d} stroke={color} strokeWidth={2.6} fill="none" strokeLinejoin="round" />
      {seconds && (
        <path d={d} stroke="#ffffff" strokeWidth={3} fill="none" strokeDasharray="4 28"
          strokeLinecap="round" className="flow" style={{ animationDuration: `${seconds}s` }} />
      )}
    </g>
  );
}

/** Etiqueta com os dados do enlace, presa no trecho que chega ao nó de baixo. */
function LinkLabel({ placed }: { placed: PlacedLink }) {
  const { link, path } = placed;
  const [a, b] = path.length > 2 && dist(path[1], path[2]) > 0.1 ? [path[1], path[2]] : [path[0], path[1]];
  const mid = project({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 });
  const color = link.medium === "wifi" ? QUALITY_COLORS[link.quality] : "#cbd5e1";
  const line1 = `uso  ↓ ${formatRate(link.throughput?.downloadBps)}   ↑ ${formatRate(link.throughput?.uploadBps)}`;
  const line2 = [
    connectionLabel(link),
    link.capacity
      ? `↓ ${formatRate(link.capacity.downloadBps)} ↑ ${formatRate(link.capacity.uploadBps)}`
      : null,
    formatSignal(link.signalDbm) || null,
  ]
    .filter(Boolean)
    .join(" · ");
  const width = Math.max(line1.length, line2.length) * 6.4 + 20;
  return (
    <g transform={`translate(${mid.x}, ${mid.y})`} className="link-label">
      <rect x={-width / 2} y={-19} width={width} height={38} rx={9} fill="#0a0a0a" fillOpacity={0.82} stroke={color} strokeOpacity={0.55} />
      <text y={-3} className="link-label-rate">{line1}</text>
      <text y={12} className="link-label-meta" fill={color}>{line2}</text>
    </g>
  );
}

const dist = (a: Vec, b: Vec) => Math.hypot(a.x - b.x, a.y - b.y);

export function NetworkScene({ nodes, links, internet, selectedId, onSelect }: Props) {
  const layout = useMemo(() => computeSceneLayout(nodes, links), [nodes, links]);
  const byId = new Map(nodes.map((n) => [n.id, n]));
  const dish = nodes.find((n) => n.kind === "dish");
  const dishBase = dish && layout.infra.get(dish.id) ? project(layout.infra.get(dish.id)!) : null;
  const beamBottom = dishBase ? up(dishBase, DISH_HEIGHT + 8) : null;
  const beamTop = beamBottom ? up(beamBottom, BEAM_HEIGHT) : null;

  // Enquadra tudo o que foi desenhado.
  const all: Vec[] = [
    ...[...layout.infra.values()].flatMap((g) => [project(g), up(project(g), 110)]),
    ...[...layout.clients.values()].map((g) => project(g)),
    ...(beamTop ? [beamTop] : []),
  ];
  const minX = Math.min(...all.map((p) => p.x)) - 160;
  const maxX = Math.max(...all.map((p) => p.x)) + 160;
  const minY = Math.min(...all.map((p) => p.y)) - 50;
  const maxY = Math.max(...all.map((p) => p.y)) + 70;

  const infraOrdered = [...layout.infra.entries()].sort(([, a], [, b]) => project(a).y - project(b).y);

  return (
    <svg className="scene" viewBox={`${minX} ${minY} ${maxX - minX} ${maxY - minY}`} role="img"
      aria-label="Mapa da rede" onClick={() => onSelect(null)}>
      <defs>
        <filter id="line-glow" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="5" />
        </filter>
        <filter id="soft-glow" x="-50%" y="-50%" width="200%" height="200%">
          <feDropShadow dx="0" dy="0" stdDeviation="6" floodColor="#ffffff" floodOpacity="0.18" />
        </filter>
        <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="1" stopColor="#d4d8dd" />
        </linearGradient>
        <linearGradient id="panel-main" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="1" stopColor="#e2e5e9" />
        </linearGradient>
        <linearGradient id="plate" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="1" stopColor="#cfd3d8" />
        </linearGradient>
        <linearGradient id="beam" x1="0" y1="1" x2="0" y2="0">
          <stop offset="0" stopColor="#ffffff" stopOpacity="1" />
          <stop offset="1" stopColor="#ffffff" stopOpacity="0" />
        </linearGradient>
      </defs>

      {/* Feixe de luz da antena para o céu = a conexão com a internet. */}
      {beamBottom && beamTop && (
        <g>
          <rect x={beamTop.x - 7} y={beamTop.y} width={14} height={beamBottom.y - beamTop.y}
            fill={internet.online ? "url(#beam)" : "#ef4444"} opacity={0.35} filter="url(#line-glow)" />
          <rect x={beamTop.x - 1.5} y={beamTop.y} width={3} height={beamBottom.y - beamTop.y}
            fill={internet.online ? "url(#beam)" : "#ef4444"} />
          <g transform={`translate(${beamTop.x + 18}, ${beamTop.y + 60})`} className="beam-label">
            <text className="beam-title">Internet</text>
            <text y={18} className="link-label-rate" textAnchor="start">
              ↓ {formatRate(internet.throughput.downloadBps)}   ↑ {formatRate(internet.throughput.uploadBps)}
            </text>
            <text y={34} className="link-label-meta" fill="#a3a3a3" textAnchor="start">
              satélite · {formatLatency(internet.latencyMs)}
            </text>
          </g>
        </g>
      )}

      {layout.clientLinks.map((p) => <LinkLight key={p.link.id} placed={p} thin />)}
      {layout.infraLinks.map((p) => <LinkLight key={p.link.id} placed={p} />)}

      {[...layout.clients.entries()].map(([id, g]) => {
        const p = project(g);
        const node = byId.get(id)!;
        const link = links.find((l) => l.source === id);
        return (
          <circle key={id} cx={p.x} cy={p.y} r={4} className="client-dot"
            fill={link ? QUALITY_COLORS[link.quality] : "#e5e7eb"}>
            <title>{[
              `${node.name}${node.ip ? ` (${node.ip})` : ""}`,
              link && connectionLabel(link) + (link.signalDbm != null ? ` · ${formatSignal(link.signalDbm)}` : ""),
              link?.capacity && `Velocidade do Wi‑Fi: ↓ ${formatRate(link.capacity.downloadBps)} ↑ ${formatRate(link.capacity.uploadBps)}`,
              `Uso agora: ↓ ${formatRate(link?.throughput?.downloadBps)} ↑ ${formatRate(link?.throughput?.uploadBps)}`,
            ].filter(Boolean).join("\n")}</title>
          </circle>
        );
      })}

      {infraOrdered.map(([id, g]) => {
        const node = byId.get(id)!;
        const base = project(g);
        const devices = layout.clientsByParent.get(id)?.length ?? 0;
        const selected = selectedId === id;
        return (
          <g key={id} className="scene-node"
            onClick={(e) => { e.stopPropagation(); onSelect(selected ? null : id); }}>
            <ellipse cx={base.x} cy={base.y} rx={78} ry={40}
              className={selected ? "node-ring selected" : "node-ring"} />
            {node.kind === "dish" ? (
              <Dish base={base} />
            ) : (
              <Panel base={base} width={node.kind === "router" ? 1.35 : 1.1}
                height={node.kind === "router" ? 78 : 62} main={node.kind === "router"} />
            )}
            <text x={base.x} y={base.y + 30} className="node-title">{node.name}</text>
            <text x={base.x} y={base.y + 47} className="node-sub">
              {[node.location, devices ? `${devices} aparelho${devices > 1 ? "s" : ""}` : null, node.ip]
                .filter(Boolean)
                .join(" · ")}
            </text>
            {!node.online && <text x={base.x} y={base.y + 63} className="node-offline">sem resposta</text>}
          </g>
        );
      })}

      {layout.infraLinks.map((p) => <LinkLabel key={`label-${p.link.id}`} placed={p} />)}
    </svg>
  );
}
