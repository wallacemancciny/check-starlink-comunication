import { useEffect, useRef, useState } from "react";
import type { AccessPointStats, NetworkRepository } from "../domain/network";

/**
 * Média e pico de cada ponto de acesso desde que a tela foi aberta.
 * A API coleta continuamente; aqui só pedimos o recorte a partir da abertura.
 */
// A API coleta a cada 2 s: incluir essa folga faz a amostra mais recente já contar na abertura.
const SAMPLE_INTERVAL_MS = 2000;

export function useAccessPointStats(repository: NetworkRepository, intervalMs = 3000) {
  const [stats, setStats] = useState<AccessPointStats[]>([]);
  const repoRef = useRef(repository);
  const openedAt = useRef(new Date());

  useEffect(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout>;
    const controller = new AbortController();

    const tick = async () => {
      try {
        const since = new Date(openedAt.current.getTime() - SAMPLE_INTERVAL_MS);
        const next = await repoRef.current.getAccessPointStats(since, controller.signal);
        if (active) setStats(next);
        // Enquanto não há nada para mostrar, pergunta de novo mais cedo.
        if (active) timer = setTimeout(tick, next.length ? intervalMs : 1000);
      } catch {
        // Falha pontual: mantém os últimos números e tenta de novo no próximo ciclo.
        if (active) timer = setTimeout(tick, intervalMs);
      }
    };

    tick();
    return () => {
      active = false;
      clearTimeout(timer);
      controller.abort();
    };
  }, [intervalMs]);

  return { stats, openedAt: openedAt.current };
}
