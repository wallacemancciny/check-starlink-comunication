export function formatRate(bps: number | null | undefined): string {
  if (bps == null) return "—";
  if (bps >= 1e9) return `${(bps / 1e9).toFixed(2)} Gbps`;
  if (bps >= 1e6) return `${(bps / 1e6).toFixed(bps >= 1e8 ? 0 : 1)} Mbps`;
  if (bps >= 1e3) return `${(bps / 1e3).toFixed(0)} kbps`;
  return `${bps.toFixed(0)} bps`;
}

export function formatLatency(ms: number | null | undefined): string {
  return ms == null ? "—" : `${ms.toFixed(0)} ms`;
}

export function formatSignal(dbm: number | null | undefined): string {
  return dbm == null ? "" : `${dbm.toFixed(0)} dBm`;
}

/** Fração do enlace em uso (0 a 1), ou null quando não há velocidade conhecida. */
export function usageRatio(usedBps: number | undefined, capacityBps: number | undefined): number | null {
  if (!capacityBps || usedBps == null) return null;
  return Math.min(1, usedBps / capacityBps);
}
