"use client";

import { FormEvent, useState } from "react";
import { getDocuments, searchQuery, uploadFiles, type SearchResponse } from "@/lib/api";

type Message = {
  role: "assistant" | "user";
  content: string;
};

export default function Chat() {
  const [query, setQuery] = useState("");
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content: "Ask me anything! Search the web, upload documents, or ask questions about your files. I use hybrid search combining your documents and web results.",
    },
  ]);
  const [answer, setAnswer] = useState<SearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [docCount, setDocCount] = useState(0);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    const trimmed = query.trim();
    if (!trimmed || loading) return;

    setError(null);
    setLoading(true);
    setMessages((prev) => [...prev, { role: "user", content: trimmed }]);

    try {
      const result = await searchQuery(trimmed);
      setAnswer(result);
      setMessages((prev) => [...prev, { role: "assistant", content: result.answer }]);
      setQuery("");
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : "Something went wrong";
      setError(errorMsg);
      setMessages((prev) => [...prev, { role: "assistant", content: `Error: ${errorMsg}` }]);
    } finally {
      setLoading(false);
    }
  }

  async function onUpload(files: FileList | null) {
    if (!files?.length) return;
    setUploading(true);
    setError(null);
    try {
      await uploadFiles(Array.from(files));
      setMessages((prev) => [...prev, { role: "assistant", content: "Documents uploaded! You can now ask questions about them." }]);
      await refreshDocCount();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  async function refreshDocCount() {
    try {
      const docs = await getDocuments();
      setDocCount(docs.length);
    } catch {
      setDocCount(0);
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto flex min-h-screen max-w-6xl flex-col px-4 py-6">
        <header className="mb-6 rounded-3xl border border-slate-800 bg-slate-900/80 p-5 shadow-2xl shadow-black/20 backdrop-blur">
          <div className="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-cyan-400">AI Search Engine</p>
              <h1 className="mt-2 text-3xl font-semibold">Hybrid Search with RAG</h1>
              <p className="mt-2 max-w-2xl text-sm text-slate-400">
                Upload documents for smart retrieval or search the web. I combine both for comprehensive answers.
                {docCount > 0 && <span className="ml-2 text-cyan-400 font-medium">({docCount} documents uploaded)</span>}
              </p>
            </div>

            <label className="inline-flex cursor-pointer items-center gap-2 rounded-2xl border border-slate-700 bg-slate-800 px-4 py-3 text-sm font-medium text-slate-200 hover:bg-slate-700">
              <span>{uploading ? "Uploading..." : "Upload Docs"}</span>
              <input
                type="file"
                multiple
                accept=".pdf,.txt,.md,.csv"
                className="hidden"
                onChange={(e) => onUpload(e.target.files)}
              />
            </label>
          </div>
        </header>

        <main className="grid flex-1 gap-6 lg:grid-cols-[1.5fr_1fr]">
          <section className="flex min-h-[70vh] flex-col rounded-3xl border border-slate-800 bg-slate-900/70 shadow-2xl shadow-black/20">
            <div className="flex-1 space-y-4 overflow-y-auto p-5">
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`max-w-[90%] rounded-3xl px-4 py-3 text-sm leading-6 ${
                    message.role === "user"
                      ? "ml-auto bg-cyan-500/15 text-cyan-100 border border-cyan-500/30"
                      : "bg-slate-800 text-slate-100 border border-slate-700"
                  }`}
                >
                  {message.content}
                </div>
              ))}

              {loading && (
                <div className="max-w-[90%] rounded-3xl border border-slate-700 bg-slate-800 px-4 py-3 text-sm text-slate-300">
                  Searching...
                </div>
              )}
            </div>

            <form onSubmit={onSubmit} className="border-t border-slate-800 p-4">
              <div className="flex gap-3">
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Ask anything..."
                  className="flex-1 rounded-2xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm outline-none placeholder:text-slate-500 focus:border-cyan-500"
                />
                <button
                  type="submit"
                  disabled={loading}
                  className="rounded-2xl bg-cyan-500 px-5 py-3 text-sm font-semibold text-slate-950 hover:bg-cyan-400 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  Search
                </button>
              </div>
              {error && <p className="mt-3 text-sm text-red-400">{error}</p>}
            </form>
          </section>

          <aside className="space-y-6">
            <div className="rounded-3xl border border-slate-800 bg-slate-900/70 p-5 shadow-2xl shadow-black/20">
              <h2 className="text-lg font-semibold">Answer</h2>
              <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-slate-300">
                {answer?.answer || "No answer yet."}
              </p>
              {answer && (
                <div className="mt-4 text-xs text-slate-400">
                  <span className="rounded-full border border-slate-700 px-3 py-1 inline-block">
                    Source: {answer.source_type === "documents" ? "📄 Your Documents" : "🌐 Web Search"}
                  </span>
                </div>
              )}
            </div>

            <div className="rounded-3xl border border-slate-800 bg-slate-900/70 p-5 shadow-2xl shadow-black/20">
              <h2 className="text-lg font-semibold">Sources</h2>
              <div className="mt-4 space-y-3">
                {answer?.sources?.length ? (
                  answer.sources.map((source, idx) => (
                    <div key={idx} className="rounded-2xl border border-slate-700 bg-slate-950 p-4">
                      <div className="flex items-center gap-2">
                        <span className="text-lg">{source.type === "document" ? "📄" : "🌐"}</span>
                        {source.type === "web" ? (
                          <a
                            href={source.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-sm font-medium text-cyan-300 hover:underline flex-1"
                          >
                            {source.title}
                          </a>
                        ) : (
                          <p className="text-sm font-medium text-cyan-300 flex-1">{source.title}</p>
                        )}
                      </div>
                      <p className="mt-2 text-xs text-slate-300 line-clamp-2">{source.snippet}</p>
                    </div>
                  ))
                ) : (
                  <p className="text-sm text-slate-400">Sources will appear here after a search.</p>
                )}
              </div>
            </div>
          </aside>
        </main>
      </div>
    </div>
  );
}
