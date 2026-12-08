import type { LinkMedium, LinkQuality } from "../domain/network";

export const MEDIUM_LABELS: Record<LinkMedium, string> = {
  satellite: "satélite",
  ethernet: "cabo",
  wifi: "Wi‑Fi",
};

/** Cor da "luz" que corre pela linha, conforme a qualidade do enlace. */
export const QUALITY_COLORS: Record<LinkQuality, string> = {
  good: "#f8fafc",
  fair: "#fde68a",
  poor: "#f59e0b",
  unknown: "#94a3b8",
};

export const QUALITY_LABELS: Record<LinkQuality, string> = {
  good: "sinal bom",
  fair: "sinal médio",
  poor: "sinal fraco",
  unknown: "sinal desconhecido",
};

/** "Wi‑Fi 5 GHz", "cabo", "satélite". */
export function connectionLabel(link: { medium: LinkMedium; band: string | null }): string {
  return link.medium === "wifi" && link.band ? `Wi‑Fi ${link.band}` : MEDIUM_LABELS[link.medium];
}
