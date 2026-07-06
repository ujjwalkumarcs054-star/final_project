import React, { useState, useRef, useEffect } from "react";
import {
  MessageCircle, X, Send, ChevronDown,
  Loader2, Zap, Search, AlertCircle
} from "lucide-react";

// API Configuration
const API_BASE_URL = "http://localhost:8080/api";

// ── Quick action chips ────────────────────────────────────────────────────────
const QUICK_CHIPS = [
  { label: "Scholarships",  query: "scholarship for students" },
  { label: "Farmer Schemes", query: "farmer schemes" },
  { label: "Women Welfare", query: "women welfare schemes" },
  { label: "Health Schemes", query: "health schemes" },
  { label: "DBT Status",    query: "check DBT payment status" },
  { label: "Senior Citizen", query: "senior citizen schemes" },
];

// ── Typing indicator ──────────────────────────────────────────────────────────
const TypingDots = () => (
  <div className="flex items-center gap-1 px-4 py-3">
    {[0, 1, 2].map((i) => (
      <span
        key={i}
        className="w-2 h-2 rounded-full bg-slate-400 animate-bounce"
        style={{ animationDelay: `${i * 0.15}s`, animationDuration: "0.8s" }}
      />
    ))}
  </div>
);

// ── Message bubble ────────────────────────────────────────────────────────────
const Bubble = ({ msg, isError }) => {
  const isUser = msg.sender === "user";

  // Simple markdown-ish: bold (**text**) and bullets (•)
  const renderText = (text) =>
    text.split("\n").map((line, i) => {
      const parts = line.split(/\*\*(.*?)\*\*/g);
      return (
        <p key={i} className={line === "" ? "my-1" : "my-0.5 leading-relaxed"}>
          {parts.map((part, j) =>
            j % 2 === 1 ? (
              <strong key={j} className="font-semibold">
                {part}
              </strong>
            ) : (
              part
            )
          )}
        </p>
      );
    });

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-3 animate-fade-in`}>
      {!isUser && (
        <div className={`w-7 h-7 rounded-full flex items-center justify-center shrink-0 mr-2 mt-1 ${
          isError ? "bg-red-600" : "bg-blue-600"
        }`}>
          {isError ? <AlertCircle size={13} className="text-white" /> : <Zap size={13} className="text-white" />}
        </div>
      )}
      <div
        className={`max-w-[82%] px-4 py-3 rounded-2xl text-sm ${
          isUser
            ? "bg-blue-600 text-white rounded-br-sm"
            : isError
            ? "bg-red-50 text-red-700 border border-red-200 rounded-bl-sm shadow-sm"
            : "bg-white text-slate-700 border border-slate-200 rounded-bl-sm shadow-sm"
        }`}
      >
        {renderText(msg.text)}
      </div>
    </div>
  );
};

// ── Main ChatBot component ────────────────────────────────────────────────────
export default function ChatBot() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      sender: "bot",
      text: "👋 **Namaste!** I'm your GovScheme Assistant.\n\nAsk me about scholarships, farmer schemes, health, housing, DBT status, and more!\n\nHow can I help you today?",
    },
  ]);
  const [input, setInput] = useState("");
  const [typing, setTyping] = useState(false);
  const [loading, setLoading] = useState(false);
  const [showDBT, setShowDBT] = useState(false);
  const [dbtId, setDbtId] = useState("");

  // Tracks the scheme discussed in the previous turn, so vague
  // follow-ups ("what documents are needed for it") can be resolved
  // by the backend instead of triggering a fresh, unscoped search.
  // Sent back to the backend as `previous_scheme` on every request,
  // and updated from `context_scheme` in every response.
  const [previousScheme, setPreviousScheme] = useState(null);

  const bottomRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, typing]);

  useEffect(() => {
    if (open) setTimeout(() => inputRef.current?.focus(), 300);
  }, [open]);

  // Call backend API
  const getBackendReply = async (question) => {
    try {
      setTyping(true);
      setLoading(true);

      const response = await fetch(`${API_BASE_URL}/chat/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer dbt-user` // Simple auth for demo
        },
        // Java backend (Spring) DTOs use camelCase field names.
        body: JSON.stringify({
          question,
          previousScheme: previousScheme
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setLoading(false);
      setTyping(false);

      // Remember the scheme this answer was about, so the next
      // vague follow-up question can be scoped to it.
      if (data.contextScheme) {
        setPreviousScheme(data.contextScheme);
      }

      return data.answer || "I couldn't generate a response. Please try again.";
    } catch (error) {
      console.error("Error calling backend:", error);
      setLoading(false);
      setTyping(false);

      // Fallback to RAG service if backend is down
      try {
        const ragResponse = await fetch("http://localhost:8000/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            question,
            previous_scheme: previousScheme
          })
        });

        if (ragResponse.ok) {
          const ragData = await ragResponse.json();

          if (ragData.context_scheme) {
            setPreviousScheme(ragData.context_scheme);
          }

          return ragData.answer || "I couldn't find relevant information.";
        }
      } catch (e) {
        console.error("RAG service also unavailable:", e);
      }

      return `⚠️ **Service Temporarily Unavailable**\n\nI'm unable to connect to the backend service. Please make sure:\n\n1. The backend server is running on http://localhost:8080\n2. The RAG service is running on http://localhost:8000\n3. Your network connection is active\n\nTry again in a moment.`;
    }
  };

  const pushUserAndReply = async (text) => {
    const userMsg = { sender: "user", text };
    setMessages((p) => [...p, userMsg]);
    setTyping(true);

    const reply = await getBackendReply(text);
    setTyping(false);
    setMessages((p) => [...p, { sender: "bot", text: reply, isError: false }]);
  };

  const handleSend = () => {
    if (!input.trim() || loading) return;
    pushUserAndReply(input.trim());
    setInput("");
    setShowDBT(false);
  };

  // Quick chips represent a brand-new topic, not a follow-up to
  // whatever was discussed before — so clear any remembered scheme
  // to avoid it leaking into an unrelated search.
  const handleQuickChip = (query) => {
    setPreviousScheme(null);
    pushUserAndReply(query);
  };

  const handleDBT = () => {
    if (!dbtId.trim()) return;
    const id = dbtId.trim().toUpperCase();
    const query = `Check DBT status for ID: ${id}`;
    setPreviousScheme(null);
    setMessages((p) => [...p, { sender: "user", text: query }]);
    pushUserAndReply(query);
    setDbtId("");
    setShowDBT(false);
  };

  return (
    <>
      {/* Toggle button */}
      <button
        onClick={() => setOpen((v) => !v)}
        className="fixed bottom-6 right-6 z-50 w-14 h-14 rounded-full bg-blue-600 hover:bg-blue-700 text-white shadow-lg hover:shadow-xl transition-all duration-200 flex items-center justify-center active:scale-95"
        aria-label="Open chat"
      >
        {open ? <X size={22} /> : <MessageCircle size={22} />}
        {!open && (
          <span className="absolute -top-1 -right-1 w-4 h-4 bg-rose-500 rounded-full border-2 border-white text-[8px] flex items-center justify-center font-bold">
            1
          </span>
        )}
      </button>

      {/* Chat window */}
      {open && (
        <div className="fixed bottom-24 right-6 z-50 w-[370px] rounded-2xl shadow-2xl bg-slate-50 border border-slate-200 flex flex-col overflow-hidden animate-slide-up"
          style={{ height: "560px" }}
        >
          {/* Header */}
          <div className="bg-blue-600 px-4 py-3.5 flex items-center justify-between shrink-0">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-full bg-white/20 flex items-center justify-center">
                <Zap size={18} className="text-white" />
              </div>
              <div>
                <p className="text-white font-semibold text-sm leading-none">GovScheme AI</p>
                <p className="text-blue-200 text-xs mt-0.5 flex items-center gap-1">
                  <span className={`w-1.5 h-1.5 rounded-full ${loading ? "bg-amber-400" : "bg-emerald-400"} inline-block`} />
                  {loading ? "Processing..." : "Online · Replies instantly"}
                </p>
              </div>
            </div>
            <button
              onClick={() => setOpen(false)}
              className="text-white/70 hover:text-white transition-colors p-1 rounded-lg hover:bg-white/10"
            >
              <ChevronDown size={18} />
            </button>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto px-4 py-4 chat-scroll">
            {messages.map((msg, i) => (
              <Bubble key={i} msg={msg} isError={msg.isError} />
            ))}
            {typing && (
              <div className="flex items-center gap-2 mb-3 animate-fade-in">
                <div className="w-7 h-7 rounded-full bg-blue-600 flex items-center justify-center shrink-0">
                  <Zap size={13} className="text-white" />
                </div>
                <div className="bg-white border border-slate-200 rounded-2xl rounded-bl-sm shadow-sm">
                  <TypingDots />
                </div>
              </div>
            )}

            {/* Quick chips */}
            {messages.length <= 1 && (
              <div className="mt-2 mb-1">
                <p className="text-[11px] text-slate-400 mb-2 font-medium uppercase tracking-wide">
                  Quick Options
                </p>
                <div className="flex flex-wrap gap-2">
                  {QUICK_CHIPS.map((chip) => (
                    <button
                      key={chip.label}
                      onClick={() => handleQuickChip(chip.query)}
                      disabled={loading}
                      className="text-xs px-3 py-1.5 rounded-full border border-slate-300 bg-white text-slate-600 hover:border-blue-400 hover:text-blue-600 hover:bg-blue-50 transition-all disabled:opacity-50"
                    >
                      {chip.label}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* DBT form */}
            {showDBT && (
              <div className="mt-3 bg-white border border-slate-200 rounded-2xl p-4 shadow-sm animate-pop-in">
                <p className="text-sm font-semibold text-slate-700 mb-3">
                  🔎 Enter Reference / Aadhaar ID
                </p>
                <input
                  type="text"
                  placeholder="e.g. ABCD1234567"
                  value={dbtId}
                  onChange={(e) => setDbtId(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleDBT()}
                  disabled={loading}
                  className="w-full border border-slate-300 rounded-xl px-3 py-2.5 text-sm outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100 mb-3 transition disabled:bg-slate-100"
                />
                <div className="flex gap-2">
                  <button
                    onClick={handleDBT}
                    disabled={loading}
                    className="flex-1 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white text-sm font-medium py-2.5 rounded-xl transition-colors flex items-center justify-center gap-2"
                  >
                    {loading ? <Loader2 size={14} className="animate-spin" /> : null}
                    Check Status
                  </button>
                  <button
                    onClick={() => setShowDBT(false)}
                    disabled={loading}
                    className="px-4 border border-slate-300 text-slate-500 text-sm rounded-xl hover:bg-slate-100 transition-colors disabled:opacity-50"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}

            <div ref={bottomRef} />
          </div>

          {/* DBT shortcut bar */}
          <div className="px-4 py-2 border-t border-slate-200 bg-white shrink-0">
            <button
              onClick={() => setShowDBT((v) => !v)}
              disabled={loading}
              className="w-full flex items-center gap-2 text-xs text-blue-600 bg-blue-50 hover:bg-blue-100 transition-colors px-3 py-2 rounded-xl font-medium disabled:opacity-50"
            >
              <Search size={13} />
              Check DBT / Payment Status
            </button>
          </div>

          {/* Footer input */}
          <div className="px-3 py-3 border-t border-slate-200 bg-white shrink-0 flex items-center gap-2">
            <input
              ref={inputRef}
              type="text"
              placeholder="Ask about any scheme..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSend()}
              disabled={loading}
              className="flex-1 border border-slate-300 rounded-xl px-4 py-2.5 text-sm outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100 transition bg-slate-50 disabled:bg-slate-200"
            />
            <button
              onClick={handleSend}
              disabled={!input.trim() || loading}
              className="w-10 h-10 rounded-xl bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white flex items-center justify-center transition-all active:scale-95 shrink-0"
            >
              {loading ? <Loader2 size={15} className="animate-spin" /> : <Send size={15} />}
            </button>
          </div>
        </div>
      )}
    </>
  );
}