import { useState } from "react";
import ChatPanel from "./components/ChatPanel";
import SourceList from "./components/SourceList";
import UrlIngest from "./components/UrlIngest";
import "./App.css";

export default function App() {
  const [refreshKey, setRefreshKey] = useState(0);

  return (
    <div className="app">
      <header className="header">
        <h1>RAG App</h1>
        <p>Index web pages and chat with Gemini over your content.</p>
      </header>

      <main className="layout">
        <aside className="sidebar">
          <UrlIngest onIndexed={() => setRefreshKey((k) => k + 1)} />
          <SourceList refreshKey={refreshKey} />
        </aside>
        <ChatPanel />
      </main>
    </div>
  );
}
