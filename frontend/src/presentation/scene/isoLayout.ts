// Layout da cena isométrica: funções puras, sem React.
import type { NetworkLink, NetworkNode } from "../../domain/network";

export interface Vec {
  x: number;
  y: number;
}

/** Tamanho de uma unidade da grade, em pixels. */
export const UNIT = 64;
const COS30 = Math.cos(Math.PI / 6);

/** Converte um ponto da grade do chão (gx, gy) para a tela; `z` sobe na vertical. */
export function project(g: Vec, z = 0): Vec {
  return { x: (g.x - g.y) * COS30 * UNIT, y: (g.x + g.y) * 0.5 * UNIT - z };
}

/** Eixos da grade já projetados (deslocamento na tela para 1 unidade). */
export const AXIS_X: Vec = { x: COS30 * UNIT, y: 0.5 * UNIT };
export const AXIS_Y: Vec = { x: -COS30 * UNIT, y: 0.5 * UNIT };

export const add = (a: Vec, b: Vec): Vec => ({ x: a.x + b.x, y: a.y + b.y });
export const scale = (a: Vec, k: number): Vec => ({ x: a.x * k, y: a.y * k });

export interface PlacedLink {
  link: NetworkLink;
  /** Caminho no chão, em coordenadas de grade: sai do nó de cima e chega no de baixo. */
  path: Vec[];
}

export interface SceneLayout {
  /** Nós de infraestrutura (antena, roteador, nós mesh) em coordenadas de grade. */
  infra: Map<string, Vec>;
  /** Aparelhos (clientes), posicionados em volta do nó a que estão ligados. */
  clients: Map<string, Vec>;
  infraLinks: PlacedLink[];
  clientLinks: PlacedLink[];
  /** Para cada nó, os aparelhos ligados diretamente a ele. */
  clientsByParent: Map<string, NetworkNode[]>;
}

const DEPTH_STEP = 4.4; // distância entre níveis da árvore (eixo x da grade)
const SIBLING_STEP = 3.8; // distância entre irmãos (eixo y da grade)
const CLIENT_DISTANCE = 2.4;
const CLIENT_SPACING = 0.42;

/**
 * Monta uma árvore a partir dos enlaces (source = filho, target = quem está acima)
 * e distribui: cada nível desce no eixo x da grade, irmãos se espalham no eixo y.
 * Os enlaces viram caminhos em "L", como fios correndo pelo chão.
 */
export function computeSceneLayout(nodes: NetworkNode[], links: NetworkLink[]): SceneLayout {
  const byId = new Map(nodes.map((n) => [n.id, n]));
  const isInfra = (id: string) => {
    const kind = byId.get(id)?.kind;
    return kind === "dish" || kind === "router" || kind === "mesh_node";
  };

  const infraChildren = new Map<string, string[]>();
  const clientsByParent = new Map<string, NetworkNode[]>();
  const parentLink = new Map<string, NetworkLink>();
  for (const link of links) {
    parentLink.set(link.source, link);
    if (isInfra(link.source) && isInfra(link.target)) {
      infraChildren.set(link.target, [...(infraChildren.get(link.target) ?? []), link.source]);
    } else if (byId.get(link.source)?.kind === "client") {
      const client = byId.get(link.source)!;
      clientsByParent.set(link.target, [...(clientsByParent.get(link.target) ?? []), client]);
    }
  }
  // Nós mesh primeiro em ordem alfabética, para o desenho não "pular" entre leituras.
  for (const list of infraChildren.values()) list.sort();

  const infra = new Map<string, Vec>();
  let nextSlot = 0;
  const place = (id: string, depth: number): number => {
    const kids = infraChildren.get(id) ?? [];
    let gy: number;
    if (kids.length === 0) {
      gy = nextSlot++ * SIBLING_STEP;
    } else {
      const ys = kids.map((k) => place(k, depth + 1));
      gy = (Math.min(...ys) + Math.max(...ys)) / 2;
    }
    infra.set(id, { x: depth * DEPTH_STEP, y: gy });
    return gy;
  };
  const dish = nodes.find((n) => n.kind === "dish");
  if (dish) place(dish.id, 0);
  // Nós de infraestrutura sem caminho até a antena ficam numa fileira à parte.
  for (const n of nodes) if (isInfra(n.id) && !infra.has(n.id)) place(n.id, 1);

  const infraLinks: PlacedLink[] = [];
  for (const [childId, pos] of infra) {
    const link = parentLink.get(childId);
    const parentPos = link && infra.get(link.target);
    if (!link || !parentPos) continue;
    const corner = { x: parentPos.x, y: pos.y };
    infraLinks.push({ link, path: [parentPos, corner, pos] });
  }

  const clients = new Map<string, Vec>();
  const clientLinks: PlacedLink[] = [];
  for (const [parentId, list] of clientsByParent) {
    const center = infra.get(parentId);
    if (!center) continue;
    // Os aparelhos formam uma fileira logo "atrás" do nó, um ao lado do outro.
    list.forEach((client, i) => {
      const pos = {
        x: center.x + CLIENT_DISTANCE,
        y: center.y + (i - (list.length - 1) / 2) * CLIENT_SPACING,
      };
      clients.set(client.id, pos);
      const link = parentLink.get(client.id);
      if (link) clientLinks.push({ link, path: [center, pos] });
    });
  }

  return { infra, clients, infraLinks, clientLinks, clientsByParent };
}
