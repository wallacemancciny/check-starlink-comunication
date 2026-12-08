import type { NetworkAlert } from "../../domain/network";

interface Props {
  alert: NetworkAlert;
  onShowNode: (id: string) => void;
}

export function AlertCard({ alert, onShowNode }: Props) {
  return (
    <section className="alert">
      <h3>
        <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
          <path d="M2 9a15 15 0 0 1 20 0M5.5 12.5a10 10 0 0 1 13 0M9 16a5 5 0 0 1 6 0" fill="none"
            stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
          <circle cx="12" cy="19.5" r="1.3" fill="currentColor" />
        </svg>
        {alert.title}
      </h3>
      <p>{alert.message}</p>
      {alert.nodeId && (
        <button type="button" onClick={() => onShowNode(alert.nodeId!)}>
          Ver nó
        </button>
      )}
    </section>
  );
}
