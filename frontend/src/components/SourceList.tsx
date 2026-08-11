import { useCallback, useEffect, useState } from "react";
import { clearSources, listSources, type SourceInfo } from "../api/client";

interface SourceListProps {
  refreshKey: number;
}

export default function SourceList({ refreshKey }: SourceListProps) {
  const [sources, setSources] = useState<SourceInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [clearing, setClearing] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await listSources();
      setSources(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load sources.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load, refreshKey]);

  async function handleClear() {
    if (!confirm("Clear all indexed sources?")) return;
    setClearing(true);
    try {
      await clearSources();
      setSources([]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to clear sources.");
    } finally {
      setClearing(false);
    }
  }

  return (
    <section className="panel sidebar-panel">
      <div className="panel-header">
        <h2>Indexed Sources</h2>
        <button type="button" className="btn-secondary" onClick={handleClear} disabled={clearing || sources.length === 0}>
          {clearing ? "Clearing..." : "Clear All"}
        </button>
      </div>

      {loading && <p className="muted">Loading...</p>}
      {error && <p className="toast toast-error">{error}</p>}

      {!loading && !error && sources.length === 0 && (
        <p className="muted">No sources indexed yet.</p>
      )}

      <ul className="source-list">
        {sources.map((source) => (
          <li key={source.url}>
            <a href={source.url} target="_blank" rel="noreferrer">
              {source.url}
            </a>
            <span className="badge">{source.chunk_count} chunks</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
