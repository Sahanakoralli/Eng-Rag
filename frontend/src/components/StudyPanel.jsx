import { useState } from "react";
import { api } from "../api.js";

function Quiz({ items }) {
  const [picked, setPicked] = useState({});
  const score = items.filter((q, i) => picked[i] === q.answer).length;
  return (
    <>
      {items.map((q, i) => (
        <div className="study-card" key={i}>
          <b>{i + 1}. {q.question}</b>
          {q.options.map((o) => {
            const done = picked[i] !== undefined;
            const mark = done && o === q.answer ? " right" : done && o === picked[i] ? " wrong" : "";
            return <button key={o} className={"option" + mark} disabled={done} onClick={() => setPicked({ ...picked, [i]: o })}>{mark === " right" ? "✓ " : mark ? "✗ " : ""}{o}</button>;
          })}
          {picked[i] !== undefined && <div className="hint">{q.explanation}</div>}
        </div>
      ))}
      <div className="study-bar"><b>Score: {score} / {items.length}</b><button onClick={() => setPicked({})}>Try again</button></div>
    </>
  );
}

function Flashcards({ items }) {
  const [n, setN] = useState(0);
  const [back, setBack] = useState(false);
  const go = (step) => { setN((n + step + items.length) % items.length); setBack(false); };
  return (
    <>
      <button className="flash" onClick={() => setBack(!back)}>
        <span className="hint">{back ? "Answer" : "Question"} · click to flip</span>
        {back ? items[n].back : items[n].front}
      </button>
      <div className="study-bar">
        <button onClick={() => go(-1)}>← Previous</button><span>{n + 1} / {items.length}</span><button onClick={() => go(1)}>Next →</button>
      </div>
    </>
  );
}

export default function StudyPanel({ kind, files, hidden }) {
  const ready = files.filter((f) => f.status === "ready");
  const [chosen, setChosen] = useState("");
  const [data, setData] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const id = ready.some((f) => f.file_id === chosen) ? chosen : ready[0]?.file_id || "";
  const shown = data && data.file_id === id ? data : null;

  const load = async (refresh) => {
    setBusy(true); setError("");
    try { const r = await api.study(id, kind, refresh); setData({ ...r, key: Date.now() }); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  };

  const View = kind === "quiz" ? Quiz : Flashcards;
  return (
    <section className="study" hidden={hidden}>
      {!id ? <div className="hint">Upload a file or add a video link first, and wait until it is ready.</div> : (
        <div className="study-bar">
          <select value={id} disabled={busy} onChange={(e) => setChosen(e.target.value)} aria-label="File">
            {ready.map((f) => <option key={f.file_id} value={f.file_id}>{f.filename}</option>)}
          </select>
          <button className="primary" disabled={busy} onClick={() => load(!!shown)}>
            {busy ? "Working…" : shown ? "New set" : kind === "quiz" ? "Create quiz" : "Create flashcards"}
          </button>
        </div>
      )}
      {error && <div className="banner error">{error}</div>}
      {shown && <View key={shown.key} items={shown.items} />}
    </section>
  );
}
