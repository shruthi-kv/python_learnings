import { useEffect, useState } from "react";
import "./App.css";

// Send an HTTP request and turn API errors into visible messages.
async function apiRequest(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message =
      typeof data.detail === "string"
        ? data.detail
        : "The request failed. Check that the API is running.";
    throw new Error(message);
  }
  return data;
}

export default function App() {
  // Keep the UI state in React; the backend remains the source of indexed files.
  const [documents, setDocuments] = useState([]);
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function refreshDocuments() {
    // Load the current document list from FastAPI.
    const result = await apiRequest("/api/documents");
    setDocuments(result);
  }

  // Load documents when the page first opens.
  useEffect(() => {
    refreshDocuments().catch((requestError) => setError(requestError.message));
  }, []);

  // Upload a selected file and refresh the list after indexing.
  async function uploadFile(event) {
    const input = event.currentTarget;
    const file = input.files?.[0];
    if (!file) return;

    setLoading(true);
    setError("");
    try {
      const formData = new FormData();
      formData.append("file", file);
      const result = await apiRequest("/api/documents", {
        method: "POST",
        body: formData,
      });
      await refreshDocuments();
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text: `Added ${result.filename}. Created ${result.chunks} chunks.`,
        },
      ]);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
      input.value = "";
    }
  }

  // Send a question to FastAPI and display its answer and sources.
  async function askQuestion(event) {
    event.preventDefault();
    const text = question.trim();
    if (!text || loading) return;

    setMessages((current) => [...current, { role: "user", text }]);
    setQuestion("");
    setLoading(true);
    setError("");
    try {
      const result = await apiRequest("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: text }),
      });
      setMessages((current) => [
        ...current,
        { role: "assistant", text: result.answer, sources: result.sources },
      ]);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  // Render the document library, conversation, errors, and question form.
  return (
    <main className="page">
      <header className="page-header">
        <p className="eyebrow">LOCAL DOCUMENT Q&A</p>
        <h1>Study Notes Chat</h1>
        <p>Upload notes, then ask questions using their content.</p>
      </header>

      <div className="layout">
        {/* Upload notes and show which files are indexed. */}
        <aside className="panel library">
          <h2>Your documents</h2>
          <label htmlFor="document-file">Choose a .txt or .md file</label>
          <input
            id="document-file"
            type="file"
            accept=".txt,.md,text/plain,text/markdown"
            onChange={uploadFile}
            disabled={loading}
          />
          {documents.length === 0 ? (
            <p className="muted">No documents uploaded yet.</p>
          ) : (
            <ul className="document-list">
              {documents.map((document) => (
                <li key={document.filename}>
                  <strong>{document.filename}</strong>
                  <span>{document.chunks} chunks</span>
                </li>
              ))}
            </ul>
          )}
        </aside>

        {/* Show chat messages and submit new questions. */}
        <section className="panel chat">
          <h2>Ask your notes</h2>
          <div className="messages" aria-live="polite">
            {messages.length === 0 && (
              <p className="muted">
                Upload a document, then ask a question about it.
              </p>
            )}
            {messages.map((message, index) => (
              <article className={`message ${message.role}`} key={index}>
                <strong>{message.role === "user" ? "You" : "Assistant"}</strong>
                <p>{message.text}</p>
                {message.sources?.length > 0 && (
                  <small>Sources: {message.sources.join(", ")}</small>
                )}
              </article>
            ))}
            {loading && <p className="muted">Working…</p>}
          </div>

          {error && <p className="error" role="alert">{error}</p>}

          <form className="question-form" onSubmit={askQuestion}>
            <input
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask a question about your notes"
              aria-label="Your question"
              maxLength={1000}
              disabled={loading || documents.length === 0}
            />
            <button
              type="submit"
              disabled={loading || documents.length === 0 || !question.trim()}
            >
              Ask
            </button>
          </form>
        </section>
      </div>
    </main>
  );
}