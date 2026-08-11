export interface SourceInfo {
  url: string;
  chunk_count: number;
}

export interface IngestResponse {
  indexed_urls: string[];
  chunk_count: number;
}

export interface ChatResponse {
  answer: string;
  sources: string[];
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = typeof body.detail === "string" ? body.detail : response.statusText;
    throw new Error(detail || "Request failed");
  }

  return response.json() as Promise<T>;
}

export async function ingestUrls(urls: string[]): Promise<IngestResponse> {
  return request<IngestResponse>("/api/ingest", {
    method: "POST",
    body: JSON.stringify({ urls }),
  });
}

export async function askQuestion(question: string): Promise<ChatResponse> {
  return request<ChatResponse>("/api/chat", {
    method: "POST",
    body: JSON.stringify({ question }),
  });
}

export async function listSources(): Promise<SourceInfo[]> {
  const data = await request<{ sources: SourceInfo[] }>("/api/sources");
  return data.sources;
}

export async function clearSources(): Promise<void> {
  await request("/api/sources", { method: "DELETE" });
}
