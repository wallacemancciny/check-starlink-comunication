import { useEffect, useRef, useState } from "react";
import type { NetworkRepository, NetworkSnapshot } from "../domain/network";

const HISTORY_SIZE = 60;

export interface InternetSample {
  at: number;
  downloadBps: number;
  uploadBps: number;
}

interface State {
  snapshot: NetworkSnapshot | null;
  history: InternetSample[];
  error: string | null;
}

/** Consulta a API periodicamente e mantém um histórico curto da internet. */
export function useNetworkSnapshot(repository: NetworkRepository, intervalMs = 2000): State {
  const [state, setState] = useState<State>({ snapshot: null, history: [], error: null });
  const repoRef = useRef(repository);

  useEffect(() => {
    let controller: AbortController | null = null;
    let timer: ReturnType<typeof setTimeout>;
    let active = true;

    const tick = async () => {
      controller = new AbortController();
      try {
        const snapshot = await repoRef.current.getSnapshot(controller.signal);
        if (!active) return;
        setState((prev) => ({
          snapshot,
          error: null,
          history: [
            ...prev.history,
            {
              at: snapshot.collectedAt.getTime(),
              downloadBps: snapshot.internet.throughput.downloadBps,
              uploadBps: snapshot.internet.throughput.uploadBps,
            },
          ].slice(-HISTORY_SIZE),
        }));
      } catch (err) {
        if (!active || (err as Error).name === "AbortError") return;
        setState((prev) => ({ ...prev, error: (err as Error).message }));
      }
      if (active) timer = setTimeout(tick, intervalMs);
    };

    tick();
    return () => {
      active = false;
      clearTimeout(timer);
      controller?.abort();
    };
  }, [intervalMs]);

  return state;
}
