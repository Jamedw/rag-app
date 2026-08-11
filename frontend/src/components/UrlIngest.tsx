import { useState } from "react";
import { ingestUrls } from "../api/client";

interface UrlIngestProps {
  onIndexed: () => void;
}

export default function UrlIngest({ onIndexed }: UrlIngestProps) {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<{ type: "success" | "error"; text: string } | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const urls = text
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean);

    if (urls.length === 0) {
      setMessage({ type: "error", text: "Enter at least one URL." });
      return;
    }

    setLoading(true);
    setMessage(null);

    try {
      const result = await ingestUrls(urls);
      setMessage({
        type: "success",
        text: `Indexed ${result.indexed_urls.length} URL(s), ${result.chunk_count} chunks.`,
      });
      setText("");
      onIndexed();
    } catch (err) {
      setMessage({
        type: "error",
        text: err instanceof Error ? err.message : "Indexing failed.",
      });
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="panel">
      <h2>Index URLs</h2>
      <form onSubmit={handleSubmit}>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={"Paste URLs, one per line\nhttps://example.com/page"}
          rows={5}
          disabled={loading}
        />
        <button type="submit" disabled={loading}>
          {loading ? "Indexing..." : "Index URLs"}
        </button>
      </form>
      {message && (
        <p className={`toast toast-${message.type}`} role="status">
          {message.text}
        </p>
      )}
    </section>
  );
}
