import { useState } from "react";
import { useAccessPointStats } from "../application/useAccessPointStats";
import { useNetworkSnapshot } from "../application/useNetworkSnapshot";
import type { NetworkRepository } from "../domain/network";
import { AlertCard } from "./components/AlertCard";
import { DevicesPanel } from "./components/DevicesPanel";
import { NetworkScene } from "./components/NetworkScene";
import { StatsSidebar } from "./components/StatsSidebar";
import { StatusHeader } from "./components/StatusHeader";

export function App({ repository }: { repository: NetworkRepository }) {
  const { snapshot, history, error } = useNetworkSnapshot(repository);
  const { stats, openedAt } = useAccessPointStats(repository);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const toggle = (id: string) => setSelectedId(selectedId === id ? null : id);

  return (
    <div className="layout">
      <StatsSidebar stats={stats} openedAt={openedAt} selectedId={selectedId} onSelect={toggle} />

      <main>
        {!snapshot ? (
          error ? (
            <div className="error">Não foi possível ler a rede: {error}</div>
          ) : (
            <p className="muted">Carregando…</p>
          )
        ) : (
          <>
            <StatusHeader internet={snapshot.internet} history={history} source={snapshot.source}
              collectedAt={snapshot.collectedAt} />
            {error && <div className="error">Última leitura falhou: {error}</div>}

            <NetworkScene nodes={snapshot.nodes} links={snapshot.links} internet={snapshot.internet}
              selectedId={selectedId} onSelect={setSelectedId} />

            {snapshot.alerts.map((alert) => (
              <AlertCard key={`${alert.kind}-${alert.nodeId}`} alert={alert} onShowNode={setSelectedId} />
            ))}

            <div className="devices-header">
              <h2>{selectedId ? "Ligados neste ponto" : "Quem está ligado em cada ponto"}</h2>
              {selectedId && (
                <button type="button" className="link" onClick={() => setSelectedId(null)}>
                  ver todos
                </button>
              )}
            </div>
            <DevicesPanel nodes={snapshot.nodes} links={snapshot.links} selectedId={selectedId} />
          </>
        )}
      </main>
    </div>
  );
}
