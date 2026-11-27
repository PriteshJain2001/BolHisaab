import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { Mic, MicOff, Volume2, Wallet, TrendingUp, Users, ArrowDownLeft, ArrowUpRight, Sparkles, Trash2, CircleHelp, CheckCircle2 } from "lucide-react";
import "./style.css";

const API = "/api";
const money = (value) => new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 }).format(Number(value || 0));

function App() {
  const [summary, setSummary] = useState({ today_sales: 0, outstanding: 0, customers: 0 });
  const [items, setItems] = useState([]);
  const [transcript, setTranscript] = useState("");
  const [reply, setReply] = useState("Namaste! Mic dabakar apna hisaab boliye.");
  const [listening, setListening] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [recognitionSupported, setRecognitionSupported] = useState(true);

  async function refresh() {
    try {
      const [s, t] = await Promise.all([fetch(`${API}/summary`), fetch(`${API}/transactions`)]);
      if (!s.ok || !t.ok) throw new Error("Server se data nahi mila.");
      setSummary(await s.json());
      setItems(await t.json());
      setError("");
    } catch (e) {
      setError("Backend se connection nahi ho raha. Docker app ko restart karke dekhein.");
    }
  }

  useEffect(() => { refresh(); }, []);

  function speak(message) {
    if (!("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(message);
    utterance.lang = "hi-IN";
    utterance.rate = 0.92;
    window.speechSynthesis.speak(utterance);
  }

  async function submitCommand(text) {
    const commandText = (text || "").trim();
    if (!commandText) return;
    setBusy(true);
    setTranscript(commandText);
    setReply("Ek second, hisaab dekh raha hoon...");
    try {
      const response = await fetch(`${API}/command`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: commandText })
      });
      const data = await response.json();
      setReply(data.message || "Kuch gadbad ho gayi.");
      speak(data.message || "Kuch gadbad ho gayi.");
      await refresh();
    } catch {
      setReply("Server se baat nahi ho paayi. Dobara try karein.");
    } finally { setBusy(false); }
  }

  function startListening() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setRecognitionSupported(false);
      setReply("Is browser mein voice recognition available nahi hai. Neeche text box se command try karein.");
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.lang = "hi-IN";
    recognition.interimResults = true;
    recognition.continuous = false;
    recognition.onstart = () => { setListening(true); setError(""); };
    recognition.onresult = (event) => {
      let finalText = "";
      let interim = "";
      for (let i = event.resultIndex; i < event.results.length; i++) {
        if (event.results[i].isFinal) finalText += event.results[i][0].transcript;
        else interim += event.results[i][0].transcript;
      }
      setTranscript(finalText || interim);
      if (finalText) submitCommand(finalText);
    };
    recognition.onerror = (event) => {
      setListening(false);
      setReply(event.error === "not-allowed" ? "Mic permission allow karein." : "Awaaz clear nahi aayi. Dobara boliye.");
    };
    recognition.onend = () => setListening(false);
    recognition.start();
  }

  async function removeItem(id) {
    if (!window.confirm("Kya aap is entry ko delete karna chahte hain?")) return;
    await fetch(`${API}/transactions/${id}`, { method: "DELETE" });
    refresh();
  }

  const examples = useMemo(() => [
    "Ramesh ko 500 rupaye udhaar diye",
    "Suresh ne 300 rupaye wapas kiye",
    "Aaj 2000 rupaye ki sale hui",
    "Ramesh ka balance batao",
    "Aaj ki total sale batao"
  ], []);

  return <main className="app-shell">
    <header className="topbar">
      <div className="brand"><div className="brand-icon"><Wallet size={23}/></div><div><h1>BolHisaab</h1><span>बोलिए, हिसाब रखिए</span></div></div>
      <div className="status"><span className="live-dot"></span> Aapka digital khata</div>
    </header>

    <section className="welcome">
      <div><p className="eyebrow">NAMASTE, DUKAANDAAR JI 👋</p><h2>Ab hisaab likhna nahi,<br/><em>bas bolna hai.</em></h2>
        <p className="subhead">Apni dukaan ka udhaar aur roz ki sale Hindi mein manage karein.</p></div>
      <div className="welcome-art"><div className="art-circle"><Wallet size={52}/><span>₹</span></div><div className="art-spark">✳</div></div>
    </section>

    <section className="voice-card">
      <div className="voice-head"><div><span className="eyebrow">VOICE ASSISTANT</span><h3>Aap kya batana chahenge?</h3></div><span className="language-pill">🇮🇳 Hindi + Hinglish</span></div>
      <button className={`mic-button ${listening ? "listening" : ""}`} onClick={startListening} disabled={busy}>
        {listening ? <MicOff size={30}/> : <Mic size={30}/>}
      </button>
      <p className="mic-label">{listening ? "Sun raha hoon... ab boliye" : busy ? "Hisaab update ho raha hai..." : "Mic dabayein aur bolna shuru karein"}</p>
      <div className="transcript"><span>YOU SAID</span><p>{transcript || "Aapki awaaz yahan dikhegi..."}</p></div>
      <div className="assistant-reply"><div className="reply-icon"><Sparkles size={17}/></div><div><span>BOLHISAAB KA JAWAB</span><p>{reply}</p></div><button className="sound-button" title="Jawab suno" onClick={() => speak(reply)}><Volume2 size={19}/></button></div>
      {!recognitionSupported && <p className="browser-note">Voice recognition is browser-dependent. Text command fallback is enabled.</p>}
      <form className="manual-entry" onSubmit={(e) => { e.preventDefault(); submitCommand(e.currentTarget.elements.command.value); e.currentTarget.reset(); }}>
        <input name="command" placeholder="Ya yahan likhein: Ramesh ko 500 udhaar diye..." aria-label="Command text"/>
        <button disabled={busy}>Send</button>
      </form>
    </section>

    <section className="stats-grid">
      <Stat icon={<TrendingUp size={20}/>} label="Aaj ki sale" value={`₹${money(summary.today_sales)}`} tone="green"/>
      <Stat icon={<Wallet size={20}/>} label="Total baaki udhaar" value={`₹${money(summary.outstanding)}`} tone="orange"/>
      <Stat icon={<Users size={20}/>} label="Customers" value={summary.customers} tone="blue"/>
    </section>

    <section className="examples-section">
      <div className="section-title"><div><span className="eyebrow">TRY THESE COMMANDS</span><h3>Aise bolkar dekhein</h3></div><CircleHelp size={20}/></div>
      <div className="example-list">{examples.map((example) => <button key={example} onClick={() => submitCommand(example)}><span>“{example}”</span><ArrowUpRight size={16}/></button>)}</div>
    </section>

    <section className="ledger-section">
      <div className="section-title"><div><span className="eyebrow">RECENT ACTIVITY</span><h3>Haal ke len-den</h3></div><button className="refresh" onClick={refresh}>Refresh ↻</button></div>
      <div className="ledger">
        {items.length === 0 ? <p className="empty">Abhi koi entry nahi hai.</p> : items.map((item) => <LedgerRow key={item.id} item={item} onDelete={removeItem}/>)}
      </div>
    </section>
    {error && <div className="error-banner">{error}</div>}
    <footer>BolHisaab Prototype · Demo data is stored locally in SQLite · <span>Made for Bharat 🇮🇳</span></footer>
  </main>;
}

function Stat({ icon, label, value, tone }) {
  return <div className={`stat-card ${tone}`}><div className="stat-icon">{icon}</div><span>{label}</span><strong>{value}</strong></div>;
}

function LedgerRow({ item, onDelete }) {
  const isPositive = item.kind === "credit";
  const isSale = item.kind === "sale";
  const label = isSale ? "Sale" : isPositive ? "Udhaar diya" : "Payment mila";
  return <div className="ledger-row">
    <div className={`ledger-icon ${item.kind}`}>{isPositive ? <ArrowUpRight size={18}/> : <ArrowDownLeft size={18}/>}</div>
    <div className="ledger-info"><strong>{item.customer}</strong><span>{label} · {new Date(item.created_at).toLocaleString("en-IN", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })}</span></div>
    <strong className={`amount ${item.kind}`}>{isPositive ? "+" : ""}₹{money(item.amount)}</strong>
    <button className="delete-button" onClick={() => onDelete(item.id)} title="Delete entry"><Trash2 size={15}/></button>
  </div>;
}

createRoot(document.getElementById("root")).render(<App/>);
