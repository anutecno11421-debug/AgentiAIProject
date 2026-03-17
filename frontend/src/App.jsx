import { useState, useEffect, useRef, useCallback } from "react";

const API = "http://localhost:8000/api";

/* ─── DESIGN SYSTEM ──────────────────────────────────────────────────────────
   Aesthetic: Brutalist Swiss Grid / Engineering Instrument
   Fonts: IBM Plex Mono (display + code) + DM Sans (body)
   Palette: Near-black bg, chalk white text, acid green accent, red alert
────────────────────────────────────────────────────────────────────────────── */

const CSS = `
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=DM+Sans:wght@300;400;500;600&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg:       #0a0a0b;
  --bg1:      #111113;
  --bg2:      #18181b;
  --bg3:      #222226;
  --line:     #2a2a2f;
  --line2:    #353539;
  --text:     #f0f0f2;
  --dim:      #666670;
  --dim2:     #999;
  --acid:     #b6ff4e;
  --acid-dim: #8acc2e;
  --red:      #ff4d4d;
  --red-dim:  #cc2222;
  --blue:     #5b9cf6;
  --amber:    #f0a500;
  --teal:     #2dd4bf;
  --mono:     'IBM Plex Mono', monospace;
  --sans:     'DM Sans', sans-serif;
}

html, body { height: 100%; }
body {
  background: var(--bg);
  color: var(--text);
  font-family: var(--sans);
  font-size: 14px;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}

/* Subtle scanline texture */
body::after {
  content: '';
  position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background: repeating-linear-gradient(
    0deg,
    transparent,
    transparent 2px,
    rgba(0,0,0,0.03) 2px,
    rgba(0,0,0,0.03) 4px
  );
}

* { position: relative; z-index: 1; }

::-webkit-scrollbar { width: 3px; height: 3px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--line2); }

input, textarea, select {
  font-family: var(--sans);
  font-size: 14px;
  background: var(--bg1);
  color: var(--text);
  border: 1px solid var(--line);
  outline: none;
  transition: border-color 0.15s;
}
input:focus, textarea:focus { border-color: var(--acid); }
textarea { resize: vertical; }
select { cursor: pointer; }

@keyframes slideUp {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes fadeIn {
  from { opacity: 0; }
  to   { opacity: 1; }
}
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }
@keyframes pulseGlow {
  0%,100% { box-shadow: 0 0 0 0 rgba(182,255,78,0.4); }
  50%     { box-shadow: 0 0 0 6px rgba(182,255,78,0); }
}
@keyframes spin { to { transform: rotate(360deg); } }
    @keyframes pulse { 0%,100%{box-shadow:0 8px 32px rgba(182,255,78,0.35)} 50%{box-shadow:0 8px 48px rgba(182,255,78,0.6)} }

.slide-up { animation: slideUp 0.25s ease both; }
`;

const Style = () => <style dangerouslySetInnerHTML={{ __html: CSS }} />;

/* ─── PRIMITIVES ─────────────────────────────────────────────────────────── */

const Panel = ({ children, style = {}, accent }) => (
  <div style={{
    background: "var(--bg1)",
    border: `1px solid ${accent ? "var(--acid)" : "var(--line)"}`,
    borderRadius: 2,
    boxShadow: accent ? "0 0 0 1px rgba(182,255,78,0.12), inset 0 0 40px rgba(182,255,78,0.02)" : "none",
    ...style
  }}>{children}</div>
);

const PanelHead = ({ label, num, action, dim }) => (
  <div style={{
    display: "flex", alignItems: "center", gap: 12,
    padding: "11px 18px",
    borderBottom: "1px solid var(--line)",
    background: "var(--bg2)",
  }}>
    {num && (
      <span style={{
        fontFamily: "var(--mono)", fontSize: 10, fontWeight: 700,
        color: "var(--acid)", letterSpacing: "0.1em",
        background: "rgba(182,255,78,0.1)", border: "1px solid rgba(182,255,78,0.25)",
        padding: "1px 7px", borderRadius: 2,
      }}>{num}</span>
    )}
    <span style={{ fontFamily: "var(--mono)", fontSize: 11, fontWeight: 600, letterSpacing: "0.12em", textTransform: "uppercase", color: "var(--text)" }}>{label}</span>
    {dim && <span style={{ fontSize: 11, color: "var(--dim)", marginLeft: 4 }}>{dim}</span>}
    {action && <div style={{ marginLeft: "auto" }}>{action}</div>}
  </div>
);

const Chip = ({ children, color = "var(--acid)", bg }) => (
  <span style={{
    display: "inline-block",
    fontFamily: "var(--mono)", fontSize: 10, fontWeight: 600,
    letterSpacing: "0.08em", textTransform: "uppercase",
    padding: "2px 8px", borderRadius: 2,
    color, background: bg || `${color}18`,
    border: `1px solid ${color}40`,
    whiteSpace: "nowrap",
  }}>{children}</span>
);

const Dot = ({ color = "var(--acid)", pulse }) => (
  <span style={{
    display: "inline-block", width: 7, height: 7, borderRadius: "50%",
    background: color, flexShrink: 0,
    animation: pulse ? "pulseGlow 2s ease infinite" : "none",
  }} />
);

const Divider = ({ v }) => (
  <div style={v
    ? { width: 1, alignSelf: "stretch", background: "var(--line)", flexShrink: 0 }
    : { height: 1, background: "var(--line)" }
  } />
);

const Num = ({ value, label, color = "var(--text)" }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 2, padding: "0 18px" }}>
    <span style={{ fontFamily: "var(--mono)", fontSize: 22, fontWeight: 700, color, lineHeight: 1 }}>{value}</span>
    <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", letterSpacing: "0.15em", textTransform: "uppercase" }}>{label}</span>
  </div>
);

/* ─── BUTTON ────────────────────────────────────────────────────────────── */
const Btn = ({ children, onClick, variant = "ghost", color = "var(--acid)", disabled = false, size = "md", full }) => {
  const [h, setH] = useState(false);
  const pad = { sm: "5px 12px", md: "8px 18px", lg: "11px 28px" }[size];
  const fs  = { sm: 10, md: 11, lg: 12 }[size];
  const styles = {
    primary: {
      background: h ? "var(--acid-dim)" : "var(--acid)",
      color: "#0a0a0b",
      border: "none",
      fontWeight: 700,
    },
    outline: {
      background: h ? `${color}15` : "transparent",
      color,
      border: `1px solid ${color}55`,
    },
    ghost: {
      background: h ? "var(--bg3)" : "transparent",
      color: h ? "var(--text)" : "var(--dim2)",
      border: "1px solid " + (h ? "var(--line2)" : "var(--line)"),
    },
  }[variant] || {};

  return (
    <button
      onClick={disabled ? undefined : onClick}
      onMouseEnter={() => setH(true)}
      onMouseLeave={() => setH(false)}
      style={{
        ...styles,
        padding: pad, borderRadius: 2, cursor: disabled ? "not-allowed" : "pointer",
        fontFamily: "var(--mono)", fontSize: fs, letterSpacing: "0.08em", textTransform: "uppercase",
        opacity: disabled ? 0.4 : 1,
        transform: !disabled && h ? "translateY(-1px)" : "none",
        transition: "all 0.12s",
        whiteSpace: "nowrap",
        width: full ? "100%" : undefined,
        display: "flex", alignItems: "center", justifyContent: "center", gap: 6,
      }}
    >{children}</button>
  );
};

/* ─── FIELD ─────────────────────────────────────────────────────────────── */
const Field = ({ label, children }) => (
  <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
    <label style={{ fontFamily: "var(--mono)", fontSize: 10, fontWeight: 600, color: "var(--dim)", letterSpacing: "0.15em", textTransform: "uppercase" }}>{label}</label>
    {children}
  </div>
);

const TextInput = ({ value, onChange, onBlur, placeholder, mono, style: extraStyle }) => (
  <input value={value} onChange={onChange} onBlur={onBlur} placeholder={placeholder}
    style={{ padding: "9px 12px", borderRadius: 2, width: "100%", fontFamily: mono ? "var(--mono)" : "var(--sans)", fontSize: 13, ...extraStyle }}
  />
);

const TextArea = ({ value, onChange, placeholder, rows = 4 }) => (
  <textarea value={value} onChange={onChange} placeholder={placeholder} rows={rows}
    style={{ padding: "9px 12px", borderRadius: 2, width: "100%", lineHeight: 1.6, fontSize: 13 }}
  />
);

const Sel = ({ value, onChange, options }) => (
  <select value={value} onChange={onChange}
    style={{ padding: "9px 12px", borderRadius: 2, fontFamily: "var(--mono)", fontSize: 11, letterSpacing: "0.06em" }}>
    {options.map(o => <option key={o.value} value={o.value} style={{ background: "var(--bg1)" }}>{o.label}</option>)}
  </select>
);

/* ─── TERMINAL ──────────────────────────────────────────────────────────── */
const Terminal = ({ lines, running, title = "STDOUT" }) => {
  const ref = useRef(null);
  useEffect(() => { if (ref.current) ref.current.scrollTop = ref.current.scrollHeight; }, [lines.length]);
  if (!lines.length && !running) return null;

  const color = t =>
    t.startsWith("✓") ? "var(--acid)" :
    t.startsWith("✗") ? "var(--red)" :
    t.startsWith("⚠") ? "var(--amber)" :
    t.startsWith("→") ? "var(--dim2)" : "var(--dim2)";

  return (
    <Panel>
      <PanelHead label={title} action={running && (
        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <div style={{ width: 10, height: 10, borderRadius: "50%", border: "2px solid var(--acid)", borderTopColor: "transparent", animation: "spin 0.7s linear infinite" }} />
          <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--acid)" }}>RUNNING</span>
        </div>
      )} />
      <div ref={ref} style={{ padding: "14px 18px", maxHeight: 200, overflowY: "auto", display: "flex", flexDirection: "column", gap: 1 }}>
        {lines.map((l, i) => {
          const t = typeof l === "string" ? l : l.text;
          return (
            <div key={i} style={{ fontFamily: "var(--mono)", fontSize: 12, lineHeight: 1.8, color: color(t), animation: `fadeIn 0.1s ease ${i * 0.02}s both` }}>
              <span style={{ color: "var(--dim)", marginRight: 8, userSelect: "none" }}>{String(i + 1).padStart(2, "0")}</span>
              {t}
            </div>
          );
        })}
        {running && <span style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--acid)", animation: "blink 1s step-end infinite" }}>█</span>}
      </div>
    </Panel>
  );
};

/* ─── MODALS ────────────────────────────────────────────────────────────── */
const Overlay = ({ children, onClose }) => (
  <div style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,0.88)", zIndex: 9999, display: "flex", alignItems: "center", justifyContent: "center", padding: 24, backdropFilter: "blur(3px)" }}
    onClick={onClose}>
    <div onClick={e => e.stopPropagation()} style={{ width: "100%", maxWidth: 820, maxHeight: "88vh", display: "flex", flexDirection: "column", background: "var(--bg1)", border: "1px solid var(--line2)", borderRadius: 2, overflow: "hidden", boxShadow: "0 40px 100px rgba(0,0,0,0.8)" }}>
      {children}
    </div>
  </div>
);

const FileModal = ({ filePath, stepDefsPath, onClose }) => {
  const [activeTab, setActiveTab]   = useState("feature");
  const [featureText, setFeature]   = useState(null);
  const [stepsText, setSteps]       = useState(null);

  const loadFile = (path, setter) => {
    if (!path) return;
    fetch(`${API}/agent/file-content?path=${encodeURIComponent(path)}`)
      .then(r => r.json()).then(d => setter(d.content || "")).catch(() => setter("// Could not load file"));
  };

  useEffect(() => {
    loadFile(filePath, setFeature);
    if (stepDefsPath) loadFile(stepDefsPath, setSteps);
  }, [filePath, stepDefsPath]);

  const tabs = [
    { key: "feature", label: filePath?.replace(/\\/g, "/").split("/").pop() || "Feature File", icon: "📄", content: featureText },
    ...(stepDefsPath ? [{ key: "defs", label: stepDefsPath?.replace(/\\/g, "/").split("/").pop() || "Step Definitions", icon: "🔧", content: stepsText }] : []),
  ];
  const active = tabs.find(t => t.key === activeTab) || tabs[0];
  const download = () => {
    const b = new Blob([active.content || ""], { type: "text/plain" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = active.label; a.click();
  };

  return (
    <Overlay onClose={onClose}>
      <PanelHead label="Generated Files" num="FILE" action={
        <div style={{ display: "flex", gap: 8 }}>
          <Btn size="sm" variant="outline" color="var(--blue)" onClick={download}>↓ Download</Btn>
          <Btn size="sm" variant="ghost" onClick={onClose}>✕</Btn>
        </div>
      } />
      {/* File tabs */}
      <div style={{ display: "flex", borderBottom: "1px solid var(--line)", background: "var(--bg2)", flexShrink: 0 }}>
        {tabs.map(t => (
          <button key={t.key} onClick={() => setActiveTab(t.key)} style={{
            padding: "9px 18px", background: "none", border: "none", cursor: "pointer",
            borderBottom: activeTab === t.key ? "2px solid var(--acid)" : "2px solid transparent",
            fontFamily: "var(--mono)", fontSize: 11, letterSpacing: "0.05em",
            color: activeTab === t.key ? "var(--acid)" : "var(--dim)",
            display: "flex", alignItems: "center", gap: 7, transition: "all 0.12s",
          }}>
            <span>{t.icon}</span>
            <span>{t.label}</span>
          </button>
        ))}
      </div>
      <div style={{ flex: 1, overflow: "auto", padding: 18 }}>
        {!active.content
          ? <div style={{ color: "var(--dim)", textAlign: "center", padding: 40, fontFamily: "var(--mono)" }}>Loading...</div>
          : <pre style={{ fontFamily: "var(--mono)", fontSize: 12, lineHeight: 1.8, color: "var(--dim2)", background: "var(--bg)", border: "1px solid var(--line)", borderRadius: 2, padding: "14px 18px", whiteSpace: "pre-wrap", wordBreak: "break-all" }}>{active.content}</pre>
        }
      </div>
    </Overlay>
  );
};

const StepDefsModal = ({ testId, filePath, onClose }) => {
  const [text, setText] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (filePath) {
      // Load directly from file path
      fetch(`${API}/agent/file-content?path=${encodeURIComponent(filePath)}`)
        .then(r => r.json())
        .then(d => setText(d.content || "// Empty file"))
        .catch(() => setError("Could not load step definitions file"));
    } else if (testId) {
      // Try to find via steps endpoint
      fetch(`${API}/agent/steps?test_id=${testId}`)
        .then(r => r.json())
        .then(d => {
          if (d.step_defs_path) {
            fetch(`${API}/agent/file-content?path=${encodeURIComponent(d.step_defs_path)}`)
              .then(r => r.json())
              .then(d2 => setText(d2.content || "// Empty file"))
              .catch(() => setError("Could not load file"));
          } else {
            setError("Step definitions file not found. Please regenerate the test.");
          }
        })
        .catch(() => setError("Could not fetch step definitions"));
    }
  }, [testId, filePath]);

  const fileName = filePath?.replace(/\\/g, "/").split("/").pop() || "step_definitions.py";

  const download = () => {
    if (!text) return;
    const b = new Blob([text], { type: "text/plain" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = fileName; a.click();
  };

  return (
    <Overlay onClose={onClose}>
      <PanelHead label="Step Definitions" num="DEFS" action={
        <div style={{ display: "flex", gap: 8 }}>
          {text && <Btn size="sm" variant="outline" color="var(--blue)" onClick={download}>↓ Download</Btn>}
          <Btn size="sm" variant="ghost" onClick={onClose}>✕</Btn>
        </div>
      } />
      <div style={{ padding: "8px 18px", borderBottom: "1px solid var(--line)", background: "var(--bg2)" }}>
        <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--amber)" }}>🔧 {fileName}</span>
      </div>
      <div style={{ flex: 1, overflow: "auto", padding: 18 }}>
        {error
          ? <div style={{ color: "var(--red)", fontFamily: "var(--mono)", fontSize: 12, padding: 20 }}>{error}</div>
          : !text
          ? <div style={{ color: "var(--dim)", textAlign: "center", padding: 40, fontFamily: "var(--mono)" }}>Loading...</div>
          : <pre style={{ fontFamily: "var(--mono)", fontSize: 12, lineHeight: 1.8, color: "var(--dim2)", background: "var(--bg)", border: "1px solid var(--line)", borderRadius: 2, padding: "14px 18px", whiteSpace: "pre-wrap", wordBreak: "break-all" }}>{text}</pre>
        }
      </div>
    </Overlay>
  );
};

const StepsModal = ({ testId, title, onClose }) => {
  const [data, setData] = useState(null);
  useEffect(() => {
    fetch(`${API}/agent/steps?test_id=${encodeURIComponent(testId)}`).then(r => r.json()).then(setData).catch(() => {});
  }, [testId]);
  const ac = { navigate: "var(--blue)", click: "var(--amber)", type: "var(--acid)", fill: "var(--acid)", assert: "var(--teal)", wait: "var(--dim)", scroll: "var(--dim)" };
  return (
    <Overlay onClose={onClose}>
      <PanelHead label={title} num="STEPS" dim={data ? `${data.total_steps} steps` : ""} action={<Btn size="sm" variant="ghost" onClick={onClose}>✕</Btn>} />
      <div style={{ flex: 1, overflow: "auto" }}>
        {!data
          ? <div style={{ color: "var(--dim)", textAlign: "center", padding: 40, fontFamily: "var(--mono)" }}>Loading...</div>
          : data.steps?.map((s, i) => {
            const c = ac[s.action] || "var(--dim2)";
            return (
              <div key={s.step_id} style={{ display: "flex", gap: 16, padding: "14px 18px", borderBottom: "1px solid var(--line)", animation: `slideUp 0.2s ease ${i * 0.03}s both` }}>
                <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--dim)", width: 20, flexShrink: 0, paddingTop: 2 }}>{String(s.step_number).padStart(2, "0")}</span>
                <div style={{ width: 3, background: c, borderRadius: 2, flexShrink: 0, opacity: 0.7 }} />
                <div style={{ flex: 1 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
                    <Chip color={c}>{s.action}</Chip>
                    <span style={{ fontSize: 13, color: "var(--text)" }}>{s.target}</span>
                  </div>
                  {s.value && <div style={{ marginTop: 5, fontFamily: "var(--mono)", fontSize: 11, color: "var(--acid)" }}>→ "{s.value}"</div>}
                  {s.gherkin && <div style={{ marginTop: 5, fontSize: 11, color: "var(--dim)", fontStyle: "italic" }}>{s.gherkin}</div>}
                </div>
              </div>
            );
          })}
      </div>
    </Overlay>
  );
};

/* ─── RUN PANEL ─────────────────────────────────────────────────────────── */
const RunPanel = ({ result, onShowSteps, onShowFile, onShowDefs }) => {
  const [status, setStatus]   = useState(null);
  const [logs, setLogs]       = useState([]);
  const [report, setReport]   = useState(null);
  const [seenSteps, setSeenSteps] = useState(0);
  const [headless, setHeadless] = useState(false);
  const logsEndRef = useRef(null);
  const addLog = t => setLogs(p => [...p, t]);

  useEffect(() => { logsEndRef.current?.scrollIntoView({ behavior: "smooth" }); }, [logs]);

  const run = async () => {
    setStatus("queued"); setLogs([]); setReport(null); setSeenSteps(0);
    addLog("→ Submitting test to runner...");
    addLog(`→ Steps to execute: ${(result.rawSteps || []).length}`);
    try {
      const payload = {
        test: {
          test_id: result.test_id,
          title: result.title,
          url: result.url,
          steps: result.rawSteps || []
        },
        reharvest: false,
        headless: headless,
        stop_on_fail: false
      };
      const r = await fetch(`${API}/runner/run-async`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!r.ok) { const e = await r.text(); throw new Error(e); }
      const d = await r.json();
      setStatus("running");
      addLog(`✓ Run started — ID: ${d.run_id}`);
      addLog("→ Opening Chromium browser on your machine...");
      addLog("→ Navigating to " + result.url);

      let n = 0;
      let lastStepCount = 0;
      const t = setInterval(async () => {
        n++;
        try {
          const sr = await fetch(`${API}/runner/status/${d.run_id}`).then(x => x.json()).catch(() => ({}));

          // Stream new steps as they complete
          const completedSteps = sr.steps || [];
          if (completedSteps.length > lastStepCount) {
            for (let i = lastStepCount; i < completedSteps.length; i++) {
              const s = completedSteps[i];
              const icon = s.status === "passed" ? "✓" : "✗";
              const color = s.status === "passed" ? "green" : "red";
              addLog(`${icon} [${(s.action||"?").toUpperCase()}] ${s.target||""} ${s.value ? "→ "+s.value : ""}  (${s.duration_ms||0}ms)`);
              if (s.error) addLog(`  ⚠ Error: ${s.error}`);
            }
            lastStepCount = completedSteps.length;
          }

          // Show live status line while running
          if (sr.status === "running" && completedSteps.length > 0) {
            // already streaming above
          }

          if (["passed", "failed", "error"].includes(sr.status)) {
            clearInterval(t);
            setStatus(sr.status);
            setReport(sr);
            if (sr.error && completedSteps.length === 0) {
              addLog(`✗ Runner error: ${sr.error}`);
            }
            const summary = sr.status === "passed"
              ? `✓ PASSED — All ${sr.steps_total} steps passed`
              : `✗ FAILED — ${sr.steps_failed}/${sr.steps_total} steps failed`;
            addLog(summary);
            // Notify Reports tab to refresh immediately
            window.dispatchEvent(new CustomEvent('testRunComplete', { detail: sr }));
            return;
          }

          if (n > 120) { clearInterval(t); setStatus("error"); addLog("⚠ Timeout after 4 minutes"); }
        } catch (pollErr) {
          addLog(`⚠ Poll error: ${pollErr.message}`);
        }
      }, 1000);
    } catch (e) {
      addLog(`✗ Launch error: ${e.message}`);
      setStatus("error");
    }
  };

  const sc = status === "passed" ? "var(--acid)" : status === "failed" || status === "error" ? "var(--red)" : "var(--amber)";

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
      {/* Generated bar */}
      <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "14px 18px", background: "rgba(182,255,78,0.04)", border: "1px solid rgba(182,255,78,0.2)", borderRadius: 2, flexWrap: "wrap", gap: 12 }}>
        <Dot color="var(--acid)" pulse />
        <div style={{ flex: 1 }}>
          <div style={{ fontFamily: "var(--mono)", fontSize: 13, fontWeight: 700, color: "var(--acid)" }}>TEST GENERATED</div>
          <div style={{ fontSize: 11, color: "var(--dim)", marginTop: 2, fontFamily: "var(--mono)" }}>
            {result.steps} steps · <span style={{ color: "var(--dim2)" }}>{result.file_path?.split(/[\\/]/).pop()}</span>
          </div>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <Btn size="sm" variant="outline" color="var(--blue)" onClick={onShowSteps}>STEPS</Btn>
          <Btn size="sm" variant="outline" color="var(--dim2)" onClick={onShowFile}>FEATURE FILE</Btn>
          <Btn size="sm" variant="outline" color="var(--amber)" onClick={onShowDefs}>STEP DEFS</Btn>
          <label style={{ display: "flex", alignItems: "center", gap: 6, cursor: "pointer", userSelect: "none" }}>
            <input
              type="checkbox"
              checked={headless}
              onChange={e => setHeadless(e.target.checked)}
              style={{ accentColor: "var(--acid)", width: 14, height: 14 }}
            />
            <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim2)" }}>HEADLESS</span>
          </label>
          <Btn size="sm" variant="primary" onClick={run} disabled={status === "running" || status === "queued"}>
            {status === "running" ? "RUNNING…" : status === "queued" ? "QUEUED…" : headless ? "▶ RUN HEADLESS" : "▶ RUN IN BROWSER"}
          </Btn>
        </div>
      </div>

      <Terminal lines={logs} running={status === "running" || status === "queued"} title="BROWSER EXECUTION" />

      {report && (status === "passed" || status === "failed") && (
        <div style={{ border: `1px solid ${sc}55`, borderRadius: 2, overflow: "hidden", animation: "slideUp 0.25s ease" }}>
          <div style={{ padding: "14px 18px", display: "flex", alignItems: "center", gap: 16, flexWrap: "wrap", background: `${sc}08`, borderBottom: `1px solid ${sc}30` }}>
            <span style={{ fontFamily: "var(--mono)", fontSize: 16, fontWeight: 700, color: sc }}>
              {status === "passed" ? "● PASS" : "● FAIL"}
            </span>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: 12, color: "var(--dim2)", fontFamily: "var(--mono)" }}>
                {report.steps_passed}/{report.steps_total} passed · {report.locators_healed || 0} healed · {Math.round((report.duration_ms || 0) / 1000)}s
              </div>
            </div>
            <div style={{ display: "flex", gap: 16 }}>
              {[[report.steps_passed, "var(--acid)", "PASS"], [report.steps_failed, "var(--red)", "FAIL"], [report.locators_healed || 0, "var(--teal)", "HEALED"]].map(([v, c, l]) => (
                <div key={l} style={{ textAlign: "center" }}>
                  <div style={{ fontFamily: "var(--mono)", fontSize: 20, fontWeight: 700, color: c }}>{v}</div>
                  <div style={{ fontSize: 9, color: "var(--dim)", fontFamily: "var(--mono)", letterSpacing: "0.1em" }}>{l}</div>
                </div>
              ))}
            </div>
            <Btn size="sm" variant="outline" color="var(--blue)" onClick={() => window.open(`http://localhost:8000/api/runner/report/${report.run_id}/html`, "_blank")}>REPORT ↗</Btn>
          </div>
          {/* Progress bar */}
          <div style={{ height: 3, background: "var(--bg3)" }}>
            <div style={{ height: "100%", background: sc, width: `${report.steps_total ? report.steps_passed / report.steps_total * 100 : 0}%`, transition: "width 0.6s ease" }} />
          </div>
          {/* Step pills */}
          <div style={{ padding: "12px 18px", display: "flex", gap: 5, flexWrap: "wrap" }}>
            {(report.steps || []).map((s, i) => {
              const ok = s.status === "passed";
              return (
                <div key={i} title={`${s.action}: ${s.target}`}
                  style={{ fontFamily: "var(--mono)", fontSize: 10, padding: "3px 10px", borderRadius: 2, border: `1px solid ${ok ? "rgba(182,255,78,0.3)" : "rgba(255,77,77,0.3)"}`, color: ok ? "var(--acid)" : "var(--red)", background: ok ? "rgba(182,255,78,0.06)" : "rgba(255,77,77,0.06)" }}>
                  {ok ? "✓" : "✗"} {String(i + 1).padStart(2, "0")}
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};

/* ─── SIDEBAR WIDGETS ───────────────────────────────────────────────────── */
const WeeklyTrend = () => {
  const [open, setOpen] = useState(false);
  const days = ["M", "T", "W", "T", "F", "S", "S"];
  const data = [{ p: 4, f: 1 }, { p: 3, f: 2 }, { p: 5, f: 0 }, { p: 7, f: 1 }, { p: 2, f: 3 }, { p: 6, f: 0 }, { p: 4, f: 1 }];
  const max = Math.max(...data.map(d => d.p + d.f), 1);
  const totalP = data.reduce((a, d) => a + d.p, 0);
  const totalF = data.reduce((a, d) => a + d.f, 0);

  return (
    <Panel>
      {/* Compact header button */}
      <button onClick={() => setOpen(o => !o)} style={{
        width: "100%", display: "flex", alignItems: "center", gap: 10,
        padding: "10px 14px", background: "none", border: "none", cursor: "pointer",
        borderBottom: open ? "1px solid var(--line)" : "none",
      }}>
        <span style={{ fontFamily: "var(--mono)", fontSize: 10, fontWeight: 700, color: "var(--dim2)", letterSpacing: "0.1em", flex: 1, textAlign: "left" }}>📈 WEEKLY TREND</span>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--acid)" }}>✓{totalP}</span>
          <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--red)" }}>✗{totalF}</span>
          <span style={{ color: "var(--dim)", fontSize: 10 }}>{open ? "▲" : "▼"}</span>
        </div>
      </button>
      {/* Expandable chart */}
      {open && (
        <div style={{ padding: "12px 14px", animation: "slideUp 0.15s ease" }}>
          <div style={{ display: "flex", gap: 4, alignItems: "flex-end", height: 60, marginBottom: 6 }}>
            {data.map((d, i) => (
              <div key={i} style={{ flex: 1, display: "flex", flexDirection: "column", gap: 1, justifyContent: "flex-end", height: "100%" }}>
                {d.f > 0 && <div style={{ background: "var(--red)", opacity: 0.7, borderRadius: "1px 1px 0 0", height: `${d.f / max * 100}%`, minHeight: 2 }} />}
                {d.p > 0 && <div style={{ background: "var(--acid)", opacity: 0.85, borderRadius: d.f > 0 ? 0 : "1px 1px 0 0", height: `${d.p / max * 100}%`, minHeight: 2 }} />}
              </div>
            ))}
          </div>
          <div style={{ display: "flex", gap: 4 }}>
            {days.map((d, i) => <div key={i} style={{ flex: 1, textAlign: "center", fontFamily: "var(--mono)", fontSize: 8, color: "var(--dim)" }}>{d}</div>)}
          </div>
          <div style={{ display: "flex", gap: 12, marginTop: 8 }}>
            {[["var(--acid)", "Passed"], ["var(--red)", "Failed"]].map(([c, l]) => (
              <div key={l} style={{ display: "flex", alignItems: "center", gap: 4 }}>
                <div style={{ width: 6, height: 6, background: c, borderRadius: 1 }} />
                <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)" }}>{l}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </Panel>
  );
};

const RecentFiles = () => {
  const [files, setFiles] = useState([]);
  useEffect(() => { fetch(`${API}/agent/files`).then(r => r.json()).then(d => setFiles((d.files || []).slice(0, 8))).catch(() => {}); }, []);
  const ec = { ".feature": "var(--acid)", ".spec.js": "var(--blue)", ".py": "var(--amber)", ".cy.js": "var(--teal)" };
  const ago = iso => { if (!iso) return ""; const s = (Date.now() - new Date(iso)) / 1000; return s < 60 ? Math.round(s) + "s" : s < 3600 ? Math.round(s / 60) + "m" : Math.round(s / 3600) + "h"; };
  return (
    <Panel>
      <PanelHead label="Recent Files" />
      <div style={{ padding: "4px 0" }}>
        {files.length === 0
          ? <div style={{ padding: "20px 18px", color: "var(--dim)", fontSize: 12, fontFamily: "var(--mono)" }}>No files yet</div>
          : files.map((f, i) => {
            const ext = Object.keys(ec).find(k => f.name.endsWith(k)) || "";
            const c = ec[ext] || "var(--dim)";
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", gap: 10, padding: "8px 18px", borderBottom: i < files.length - 1 ? "1px solid var(--line)" : "none" }}>
                <div style={{ width: 2, height: 16, background: c, borderRadius: 1, flexShrink: 0 }} />
                <span style={{ flex: 1, fontSize: 12, color: "var(--dim2)", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{f.name}</span>
                <Chip color={c}>{ext.replace(".", "") || "txt"}</Chip>
                <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim)", flexShrink: 0 }}>{ago(f.modified)}ago</span>
              </div>
            );
          })}
      </div>
    </Panel>
  );
};


/* ─── RECORD MODE PANEL ─────────────────────────────────────────────────── */
const RecordPanel = ({ onTestGenerated }) => {
  const [recUrl, setRecUrl]       = useState("https://");
  const [sessionId, setSessionId] = useState(null);
  const [isRecording, setIsRec]   = useState(false);
  const [actions, setActions]     = useState([]);
  const [status, setStatus]       = useState(null); // null | recording | stopped | generating | done | error
  const [logs, setLogs]           = useState([]);
  const [recType, setRecType]     = useState("bdd");
  const [result, setResult]       = useState(null);
  const [showD, setSD]            = useState(false);
  const [showF, setSF]            = useState(false);
  const addLog = t => setLogs(p => [...p, t]);

  // Inject recorder script into opened browser tab via backend
  const startRecording = async () => {
    if (!recUrl || recUrl === "https://") return;
    try {
      setActions([]); setLogs([]); setResult(null);
      addLog("→ Starting recording session...");
      const r = await fetch(`${API}/recorder/start`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: recUrl, test_type: recType }),
      });
      const d = await r.json();
      setSessionId(d.session_id);
      setIsRec(true);
      setStatus("recording");
      addLog(`✓ Session started: ${d.session_id}`);
      addLog("→ Open your browser and interact with the page");
      addLog("→ Click, type, navigate — all actions are recorded");
      addLog("⚡ Use the action buttons below to record manually");
    } catch (e) {
      addLog(`✗ Failed to start: ${e.message}`);
      setStatus("error");
    }
  };

  const addAction = (type, target, value = "") => {
    const action = {
      type, target, value,
      timestamp: Date.now(),
      url: recUrl,
    };
    setActions(p => [...p, action]);
    addLog(`+ [${type.toUpperCase()}] ${target}${value ? ` → "${value}"` : ""}`);
  };

  const removeAction = (i) => {
    setActions(p => p.filter((_, idx) => idx !== i));
  };

  const stopRecording = () => {
    setIsRec(false);
    setStatus("stopped");
    addLog(`✓ Recording stopped — ${actions.length} actions captured`);
  };

  const generateFromRecording = async () => {
    if (!sessionId || actions.length === 0) {
      addLog("✗ No actions to generate from"); return;
    }
    setStatus("generating");
    addLog("→ Saving recorded actions...");
    try {
      await fetch(`${API}/recorder/actions`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, actions }),
      });
      addLog("→ Sending to AI agent...");
      const r = await fetch(`${API}/recorder/generate`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, test_type: recType, title: `Recorded Test - ${recUrl}` }),
      });
      if (!r.ok) { const e = await r.json(); throw new Error(e.detail || "Failed"); }
      const t = await r.json();
      addLog(`✓ Generated ${t.steps?.length || 0} test steps`);
      addLog(`✓ Saved as ${t.file_path?.split(/[\\/]/).pop()}`);
      if (t.step_defs_path) addLog("✓ Step definitions saved");
      setStatus("done");
      setResult({ test_id: t.test_id, title: t.title, url: recUrl, steps: t.steps?.length || 0, file_path: t.file_path, step_defs_path: t.step_defs_path || null, rawSteps: t.steps || [] });
      if (onTestGenerated) onTestGenerated(t);
    } catch (e) {
      addLog(`✗ ${e.message}`);
      setStatus("error");
    }
  };

  const reset = () => {
    setSessionId(null); setIsRec(false); setActions([]);
    setStatus(null); setLogs([]); setResult(null);
  };

  const actionTypes = [
    { type: "navigate", label: "🌐 Navigate", color: "var(--blue)",   needsValue: false, targetPlaceholder: "URL to navigate to" },
    { type: "click",    label: "👆 Click",    color: "var(--acid)",   needsValue: false, targetPlaceholder: "Element name e.g. Login button" },
    { type: "type",     label: "⌨ Type",      color: "var(--amber)",  needsValue: true,  targetPlaceholder: "Field name e.g. username input" },
    { type: "assert",   label: "✓ Assert",    color: "var(--teal)",   needsValue: false, targetPlaceholder: "Element to verify e.g. success message" },
    { type: "scroll",   label: "↕ Scroll",    color: "var(--dim2)",   needsValue: false, targetPlaceholder: "Element to scroll to" },
  ];
  const [selAction, setSelAction]   = useState("click");
  const [actTarget, setActTarget]   = useState("");
  const [actValue, setActValue]     = useState("");
  const selDef = actionTypes.find(a => a.type === selAction) || actionTypes[0];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      {showF && result?.file_path && <FileModal filePath={result.file_path} stepDefsPath={result.step_defs_path} onClose={() => setSF(false)} />}
      {showD && <StepDefsModal testId={result?.test_id} filePath={result?.step_defs_path} onClose={() => setSD(false)} />}

      {/* Header */}
      <Panel>
        <PanelHead label="Record Mode" num="REC" action={
          status && <Btn size="sm" variant="ghost" onClick={reset}>↺ Reset</Btn>
        } />
        <div style={{ padding: "14px 20px", display: "flex", flexDirection: "column", gap: 14 }}>

          {/* URL + type row */}
          <div style={{ display: "grid", gridTemplateColumns: "1fr auto auto", gap: 10, alignItems: "end" }}>
            <div>
              <div style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", letterSpacing: "0.12em", marginBottom: 5 }}>TARGET URL</div>
              <input value={recUrl} onChange={e => setRecUrl(e.target.value)}
                disabled={isRecording}
                placeholder="https://your-app.com"
                style={{ padding: "9px 12px", borderRadius: 2, width: "100%", fontFamily: "var(--mono)", fontSize: 12, opacity: isRecording ? 0.6 : 1 }}
              />
            </div>
            <div>
              <div style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", letterSpacing: "0.12em", marginBottom: 5 }}>FORMAT</div>
              <select value={recType} onChange={e => setRecType(e.target.value)} disabled={isRecording}
                style={{ padding: "9px 10px", borderRadius: 2, fontFamily: "var(--mono)", fontSize: 11 }}>
                <option value="bdd">BDD / Gherkin</option>
                <option value="playwright_ts">Playwright TS</option>
                <option value="playwright_js">Playwright JS</option>
                <option value="selenium_java">Selenium Java</option>
                <option value="selenium_python">Selenium Python</option>
                <option value="robot">Robot Framework</option>
              </select>
            </div>
            {!isRecording && status !== "stopped"
              ? <Btn variant="primary" onClick={startRecording} style={{ alignSelf: "end", padding: "9px 18px" }}>⏺ START</Btn>
              : isRecording
              ? <Btn variant="outline" color="var(--red)" onClick={stopRecording} style={{ alignSelf: "end", padding: "9px 18px" }}>⏹ STOP</Btn>
              : null
            }
          </div>

          {/* Recording status indicator */}
          {isRecording && (
            <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "10px 14px", background: "rgba(255,77,77,0.08)", border: "1px solid rgba(255,77,77,0.3)", borderRadius: 4 }}>
              <div style={{ width: 10, height: 10, borderRadius: "50%", background: "var(--red)", animation: "blink 1s step-end infinite", flexShrink: 0 }} />
              <span style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--red)", fontWeight: 700 }}>RECORDING</span>
              <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--dim)" }}>{actions.length} actions captured</span>
              <span style={{ marginLeft: "auto", fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim)" }}>{recUrl}</span>
            </div>
          )}

          {/* Action recorder */}
          {(isRecording || status === "stopped") && (
            <div style={{ border: "1px solid var(--line2)", borderRadius: 4, padding: 14, display: "flex", flexDirection: "column", gap: 10 }}>
              <div style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim)", letterSpacing: "0.1em" }}>ADD ACTION</div>

              {/* Action type pills */}
              <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                {actionTypes.map(a => (
                  <button key={a.type} onClick={() => setSelAction(a.type)} style={{
                    padding: "5px 12px", border: `1px solid ${selAction === a.type ? a.color : "var(--line)"}`,
                    borderRadius: 3, background: selAction === a.type ? `${a.color}22` : "transparent",
                    color: selAction === a.type ? a.color : "var(--dim)", cursor: "pointer",
                    fontFamily: "var(--mono)", fontSize: 10, transition: "all 0.12s",
                  }}>{a.label}</button>
                ))}
              </div>

              {/* Target + value inputs */}
              <div style={{ display: "grid", gridTemplateColumns: selDef.needsValue ? "1fr 1fr auto" : "1fr auto", gap: 8 }}>
                <input value={actTarget} onChange={e => setActTarget(e.target.value)}
                  placeholder={selDef.targetPlaceholder}
                  onKeyDown={e => e.key === "Enter" && actTarget && (addAction(selAction, actTarget, actValue), setActTarget(""), setActValue(""))}
                  style={{ padding: "8px 10px", borderRadius: 2, fontFamily: "var(--mono)", fontSize: 11 }}
                />
                {selDef.needsValue && (
                  <input value={actValue} onChange={e => setActValue(e.target.value)}
                    placeholder="Value to type"
                    onKeyDown={e => e.key === "Enter" && actTarget && (addAction(selAction, actTarget, actValue), setActTarget(""), setActValue(""))}
                    style={{ padding: "8px 10px", borderRadius: 2, fontFamily: "var(--mono)", fontSize: 11 }}
                  />
                )}
                <button onClick={() => { if (actTarget) { addAction(selAction, actTarget, actValue); setActTarget(""); setActValue(""); } }}
                  style={{ padding: "8px 16px", background: "var(--acid)", color: "#000", border: "none", borderRadius: 2, cursor: "pointer", fontFamily: "var(--mono)", fontSize: 11, fontWeight: 700 }}>
                  + ADD
                </button>
              </div>
            </div>
          )}

          {/* Generate button */}
          {status === "stopped" && actions.length > 0 && (
            <Btn full variant="primary" onClick={generateFromRecording} disabled={status === "generating"} size="lg">
              {status === "generating"
                ? <><div style={{ width: 10, height: 10, borderRadius: "50%", border: "2px solid #000", borderTopColor: "transparent", animation: "spin 0.7s linear infinite" }} /> Generating...</>
                : `⚡ GENERATE FROM ${actions.length} ACTIONS`}
            </Btn>
          )}
        </div>
      </Panel>

      {/* Recorded actions list */}
      {actions.length > 0 && (
        <Panel>
          <PanelHead label="Recorded Actions" num={actions.length} />
          <div style={{ maxHeight: 280, overflowY: "auto" }}>
            {actions.map((a, i) => {
              const def = actionTypes.find(x => x.type === a.type) || actionTypes[0];
              return (
                <div key={i} style={{ display: "flex", alignItems: "center", gap: 10, padding: "9px 16px", borderBottom: "1px solid var(--line)", borderLeft: `3px solid ${def.color}` }}>
                  <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim)", width: 20 }}>{String(i+1).padStart(2,"0")}</span>
                  <Chip color={def.color}>{a.type.toUpperCase()}</Chip>
                  <span style={{ flex: 1, fontSize: 12, color: "var(--text)" }}>{a.target}</span>
                  {a.value && <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--amber)" }}>→ "{a.value}"</span>}
                  <button onClick={() => removeAction(i)} style={{ background: "none", border: "none", color: "var(--dim)", cursor: "pointer", fontSize: 14, padding: "0 4px" }}>✕</button>
                </div>
              );
            })}
          </div>
        </Panel>
      )}

      {/* Output log */}
      <Terminal lines={logs} running={status === "generating" || status === "recording"} title="RECORDER OUTPUT" />

      {/* Result */}
      {status === "done" && result && (
        <Panel style={{ borderColor: "rgba(182,255,78,0.3)" }}>
          <PanelHead label="Test Generated from Recording" num="DONE" />
          <div style={{ padding: "14px 20px", display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center" }}>
            <Dot color="var(--acid)" pulse />
            <span style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--text)", flex: 1 }}>
              {result.steps} steps · {result.file_path?.split(/[\\/]/).pop()}
            </span>
            <Btn size="sm" variant="outline" color="var(--blue)" onClick={() => setSF(true)}>FEATURE FILE</Btn>
            {result.step_defs_path && <Btn size="sm" variant="outline" color="var(--amber)" onClick={() => setSD(true)}>STEP DEFS</Btn>}
          </div>
        </Panel>
      )}
    </div>
  );
};

/* ─── AI STATUS STEPS ────────────────────────────────────────────────────── */
const AI_STEPS = [
  { icon: "🌐", text: "Connecting to AI agent..." },
  { icon: "🔍", text: "Analyzing page context..." },
  { icon: "🧩", text: "Identifying UI elements..." },
  { icon: "📝", text: "Generating test steps..." },
  { icon: "💾", text: "Saving test files..." },
];

/* ─── GENERATE TAB ──────────────────────────────────────────────────────── */
const GenerateTab = ({ onRefresh, genState, setGenState }) => {
  const { genMode, url, urlError, prompt, appType, framework, status, result, logs, preview } = genState;
  const setGenMode  = v => setGenState(s => ({ ...s, genMode: v }));
  const setUrl      = v => setGenState(s => ({ ...s, url: typeof v === "function" ? v(s.url) : v }));
  const setUrlErr   = v => setGenState(s => ({ ...s, urlError: v }));
  const setP        = v => setGenState(s => ({ ...s, prompt: typeof v === "function" ? v(s.prompt) : v }));
  const setAppType  = v => setGenState(s => ({ ...s, appType: v }));
  const setFW       = v => setGenState(s => ({ ...s, framework: v }));
  const setS        = v => setGenState(s => ({ ...s, status: typeof v === "function" ? v(s.status) : v }));
  const setR        = v => setGenState(s => ({ ...s, result: typeof v === "function" ? v(s.result) : v }));
  const setLogs     = v => setGenState(s => ({ ...s, logs: typeof v === "function" ? v(s.logs) : v }));
  const setPreview  = v => setGenState(s => ({ ...s, preview: v }));
  const [aiStep, setAiStep] = useState(0);
  const [showF, setSF]      = useState(false);
  const [showS, setSS]      = useState(false);
  const [showD, setSD]      = useState(false);
  const addLog = t => setLogs(p => [...p, t]);

  // Cycle AI status messages while generating
  useEffect(() => {
    if (status !== "generating") return;
    setAiStep(0);
    const iv = setInterval(() => setAiStep(s => (s + 1) % AI_STEPS.length), 1800);
    return () => clearInterval(iv);
  }, [status]);

  const validateUrl = (u) => {
    if (!u || u === "https://") { setUrlErr("Please enter a valid URL"); return false; }
    try { new URL(u); setUrlErr(""); return true; }
    catch { setUrlErr("Invalid URL — must start with https:// or http://"); return false; }
  };

  const cleanUrl = (u) => {
    if (!u) return u;
    u = u.trim();
    ["url:", "URL:", "Url:", "navigate to ", "go to "].forEach(p => { if (u.startsWith(p)) u = u.slice(p.length).trim(); });
    if (u && !u.startsWith("http")) u = "https://" + u;
    return u;
  };

  // Map appType + framework to test_type value
  const getTestType = () => {
    if (appType === "api")     return "pytest";
    if (appType === "android") return "pytest";
    return framework;
  };

  const generate = async () => {
    const cleanedUrl = cleanUrl(url);
    setUrl(cleanedUrl);
    if (!validateUrl(cleanedUrl)) return;
    if (!prompt) return;
    setS("generating"); setR(null); setLogs([]); setPreview(null);
    addLog("→ Sending prompt to AI agent...");
    addLog(`→ App type: ${appType.toUpperCase()} | Framework: ${framework.toUpperCase()}`);
    try {
      const r = await fetch(`${API}/agent/generate`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: cleanedUrl, prompt, test_type: getTestType(), save_to_file: true }),
      });
      if (!r.ok) { const e = await r.json(); throw new Error(e.detail || "Failed"); }
      const t = await r.json();
      addLog(`✓ Generated ${t.steps?.length || 0} test steps`);
      addLog(`→ Saving as ${t.file_path?.split(/[\\/]/).pop()}...`);
      addLog("✓ File saved");
      if (t.step_defs_path) addLog(`✓ Step definitions saved`);
      // clarification notes hidden to keep output clean
      setS("done");
      setPreview(t.raw_feature || t.raw_spec || null);
      setR({ test_id: t.test_id, title: t.title, url: cleanedUrl, steps: t.steps?.length || 0, file_path: t.file_path, step_defs_path: t.step_defs_path || null, rawSteps: t.steps || [] });
      onRefresh();
    } catch (e) { addLog(`✗ ${e.message}`); setS("error"); }
  };

  const frameworkOptions = {
    web: [
      { value: "bdd",             label: "BDD / Gherkin (.feature)" },
      { value: "playwright_ts",   label: "Playwright TypeScript" },
      { value: "playwright_js",   label: "Playwright JavaScript" },
      { value: "selenium_java",   label: "Selenium + Java" },
      { value: "selenium_python", label: "Selenium + Python" },
      { value: "robot",           label: "Robot Framework" },
    ],
    api: [
      { value: "pytest",          label: "Pytest + Requests" },
      { value: "playwright_js",   label: "REST Assured (JS)" },
    ],
    android: [
      { value: "pytest",          label: "Appium + Python" },
      { value: "selenium_java",   label: "Appium + Java" },
    ],
  };

  return (
    <>
      {showF && result?.file_path && <FileModal filePath={result.file_path} stepDefsPath={result.step_defs_path} onClose={() => setSF(false)} />}
      {showD && <StepDefsModal testId={result?.test_id} filePath={result?.step_defs_path} onClose={() => setSD(false)} />}
      {showS && result?.test_id && <StepsModal testId={result.test_id} title={result.title} onClose={() => setSS(false)} />}

      <div style={{ display: "grid", gridTemplateColumns: "1fr 300px", gap: 16, alignItems: "start" }}>
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <Panel>
            <div style={{ display: "flex", borderBottom: "1px solid var(--line)" }}>
              {[["AI Test Generator", "01"], ["Record Mode", "REC"]].map(([label, num]) => (
                <button key={label} onClick={() => setGenMode(label === "Record Mode" ? "record" : "generate")}
                  style={{
                    padding: "12px 20px", background: "none", border: "none", cursor: "pointer",
                    borderBottom: `2px solid ${(label === "Record Mode" ? genMode === "record" : genMode === "generate") ? "var(--acid)" : "transparent"}`,
                    fontFamily: "var(--mono)", fontSize: 11, letterSpacing: "0.1em",
                    color: (label === "Record Mode" ? genMode === "record" : genMode === "generate") ? "var(--acid)" : "var(--dim)",
                    transition: "all 0.12s",
                  }}>
                  {label === "Record Mode" ? "⏺ " : "⚡ "}{label.toUpperCase()}
                </button>
              ))}
            </div>
            <div style={{ padding: 20, display: "flex", flexDirection: "column", gap: 16 }}>

              {genMode === "record" ? (
                <RecordPanel onTestGenerated={(t) => { onRefresh(); }} />
              ) : (<>
              {/* URL with validation */}
              <Field label="Target URL">
                <TextInput
                  value={url}
                  onChange={e => { setUrl(e.target.value); if (urlError) validateUrl(e.target.value); }}
                  onBlur={e => validateUrl(e.target.value)}
                  placeholder="https://your-app.com/login"
                  mono
                  style={{ borderColor: urlError ? "var(--red)" : undefined }}
                />
                {urlError && (
                  <div style={{ display: "flex", alignItems: "center", gap: 6, marginTop: 5 }}>
                    <span style={{ color: "var(--amber)", fontSize: 13 }}>⚠</span>
                    <span style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--amber)" }}>{urlError}</span>
                  </div>
                )}
              </Field>

              {/* App Type + Framework row */}
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
                <Field label="Test Type">
                  <Sel value={appType} onChange={e => { setAppType(e.target.value); setFW(frameworkOptions[e.target.value][0].value); }} options={[
                    { value: "web",     label: "🌐 Web" },
                    { value: "api",     label: "⚡ API" },
                    { value: "android", label: "📱 Android" },
                  ]} />
                </Field>
                <Field label="Framework">
                  <Sel value={framework} onChange={e => setFW(e.target.value)} options={frameworkOptions[appType] || frameworkOptions.web} />
                </Field>
              </div>

              {/* Prompt */}
              <Field label="Test Prompt">
                <TextArea value={prompt} onChange={e => setP(e.target.value)}
                  placeholder={"Describe the test in plain English — e.g.:\nNavigate to the login page, enter username and password, click Sign In, verify the dashboard loads"} />
              </Field>

              {/* Generate button with AI status */}
              <div>
                <Btn full variant="primary" onClick={generate}
                  disabled={!url || !prompt || !!urlError || status === "generating"} size="lg">
                  {status === "generating" ? (
                    <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                      <div style={{ width: 10, height: 10, borderRadius: "50%", border: "2px solid #0a0a0b", borderTopColor: "transparent", animation: "spin 0.7s linear infinite", flexShrink: 0 }} />
                      <span style={{ animation: "fadeIn 0.3s ease" }}>{AI_STEPS[aiStep].icon} {AI_STEPS[aiStep].text}</span>
                    </div>
                  ) : "⚡ GENERATE TEST CASE"}
                </Btn>
              </div>
            </>)}
            </div>
          </Panel>

          {/* Output terminal */}
          {genMode === "generate" && <Terminal lines={logs} running={status === "generating"} title="AI OUTPUT" />}

          {/* Generated Test Preview */}
          {genMode === "generate" && status === "done" && preview && (
            <Panel>
              <PanelHead label="Generated Test Preview" num="PREVIEW" />
              <pre style={{
                padding: "14px 18px", fontFamily: "var(--mono)", fontSize: 12,
                lineHeight: 1.8, color: "var(--acid)", background: "var(--bg)",
                margin: 0, whiteSpace: "pre-wrap", wordBreak: "break-all",
                maxHeight: 280, overflowY: "auto",
                borderTop: "1px solid var(--line)"
              }}>{preview}</pre>
            </Panel>
          )}

          {/* Run Panel */}
          {genMode === "generate" && status === "done" && result && (
            <div className="slide-up">
              <RunPanel result={result} onShowSteps={() => setSS(true)} onShowFile={() => setSF(true)} onShowDefs={() => setSD(true)} />
            </div>
          )}
        </div>

        {/* Right sidebar */}
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <WeeklyTrend />
          <RecentFiles />
        </div>
      </div>
      <AIAssistant />
    </>
  );
};

/* ─── REPORTS TAB ───────────────────────────────────────────────────────── */
const ReportsTab = () => {
  const [reports, setReports] = useState([]);
  const [sel, setSel]         = useState(null);
  const [fullReport, setFull] = useState(null);

  const prevCountRef = useRef(0);

  const load = () => {
    fetch(`${API}/runner/reports`).then(r => r.json()).then(d => {
      const rs = (d.reports || []).sort((a,b) => new Date(b.started_at||0) - new Date(a.started_at||0));
      setReports(rs);
      // Auto-select newest if a new report appeared
      if (rs.length && rs.length > prevCountRef.current) {
        setSel(rs[0]);
        prevCountRef.current = rs.length;
      } else if (rs.length && !sel) {
        setSel(rs[0]);
        prevCountRef.current = rs.length;
      }
    }).catch(() => {});
  };

  // Load on mount + poll every 3s + listen for run completion event
  useEffect(() => {
    load();
    const iv = setInterval(load, 3000);
    const onComplete = () => { load(); };
    window.addEventListener("testRunComplete", onComplete);
    return () => { clearInterval(iv); window.removeEventListener("testRunComplete", onComplete); };
  }, []);

  // Reload full report when selected run updates (e.g. status changes running→passed)
  useEffect(() => {
    if (!sel?.run_id) return;
    const fetchFull = () => {
      fetch(`${API}/runner/report/${sel.run_id}`).then(r => r.json()).then(d => {
        setFull(d);
      }).catch(() => setFull(null));
    };
    fetchFull();
    // If still running, keep polling
    const iv = setInterval(() => {
      if (sel?.status === "running" || sel?.status === "queued") {
        fetchFull();
      }
    }, 2000);
    return () => clearInterval(iv);
  }, [sel?.run_id, sel?.status]);

  const pct = fullReport ? Math.round((fullReport.steps_passed||0) / (fullReport.steps_total||1) * 100) : 0;
  const steps = fullReport?.steps || [];
  const failed_steps = steps.filter(s => s.status !== "passed");
  const stratColor2 = { id: "var(--acid)", "data-testid": "var(--blue)", name: "var(--amber)", placeholder: "var(--teal)", "aria-label": "var(--teal)", css: "var(--blue)", xpath: "var(--dim2)", text: "var(--amber)", smart: "var(--teal)", url: "var(--blue)" };

  return (
    <div style={{ display: "grid", gridTemplateColumns: "260px 1fr", gap: 16, alignItems: "start" }}>

      {/* ── Left: run list ── */}
      <div style={{ display: "flex", flexDirection: "column", gap: 6, maxHeight: "80vh", overflowY: "auto" }}>
        {reports.length === 0
          ? <Panel><div style={{ padding: "28px 18px", color: "var(--dim)", fontFamily: "var(--mono)", fontSize: 12, textAlign: "center" }}>No runs yet</div></Panel>
          : reports.map((r, i) => {
            const ok  = r.status === "passed";
            const pct2 = r.steps_total ? Math.round((r.steps_passed||0) / r.steps_total * 100) : 0;
            const isSel = sel?.run_id === r.run_id;
            return (
              <div key={i} onClick={() => setSel(r)} style={{
                padding: "10px 14px", borderRadius: 4, cursor: "pointer",
                border: `1px solid ${isSel ? (ok ? "rgba(182,255,78,0.5)" : "rgba(255,77,77,0.5)") : "var(--line)"}`,
                background: isSel ? (ok ? "rgba(182,255,78,0.05)" : "rgba(255,77,77,0.05)") : "var(--bg1)",
                borderLeft: `3px solid ${ok ? "var(--acid)" : "var(--red)"}`,
                transition: "all 0.12s",
              }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span style={{ fontFamily: "var(--mono)", fontSize: 10, fontWeight: 700, color: ok ? "var(--acid)" : "var(--red)" }}>
                    {ok ? "✓ PASS" : "✗ FAIL"}
                  </span>
                  <span style={{ fontFamily: "var(--mono)", fontSize: 10, fontWeight: 700, color: ok ? "var(--acid)" : "var(--red)" }}>
                    {pct2}%
                  </span>
                </div>
                <div style={{ fontSize: 11, color: "var(--text)", marginTop: 4, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                  {r.title || "Unnamed"}
                </div>
                <div style={{ display: "flex", gap: 8, marginTop: 5, alignItems: "center" }}>
                  <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--acid)" }}>✓{r.steps_passed || 0}</span>
                  {(r.steps_failed || 0) > 0 && <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--red)" }}>✗{r.steps_failed}</span>}
                  <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)" }}>{r.steps_total || 0} steps</span>
                  <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", marginLeft: "auto" }}>
                    {r.started_at ? new Date(r.started_at).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"}) : ""}
                  </span>
                </div>
                {/* Mini progress bar */}
                <div style={{ height: 2, background: "var(--bg3)", marginTop: 6, borderRadius: 1 }}>
                  <div style={{ height: "100%", background: ok ? "var(--acid)" : "var(--red)", width: `${pct2}%`, borderRadius: 1 }} />
                </div>
              </div>
            );
          })
        }
      </div>

      {/* ── Right: detail ── */}
      {!sel
        ? <Panel><div style={{ padding: 60, textAlign: "center", fontFamily: "var(--mono)", fontSize: 12, color: "var(--dim)" }}>← Select a run</div></Panel>
        : <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>

            {/* Summary header */}
            <Panel style={{ borderColor: sel.status === "passed" ? "rgba(182,255,78,0.3)" : "rgba(255,77,77,0.3)" }}>
              <PanelHead
                label={sel.title || "Test Run"}
                num={sel.status === "passed" ? "PASS" : "FAIL"}
                action={<Btn size="sm" variant="outline" color="var(--blue)" onClick={() => window.open(`http://localhost:8000/api/runner/report/${sel.run_id}/html`, "_blank")}>📊 FULL REPORT ↗</Btn>}
              />

              {/* Stats row */}
              <div style={{ display: "flex", padding: "16px 20px", gap: 0, borderBottom: "1px solid var(--line)" }}>
                {[
                  [pct + "%", "PASS RATE", sel.status === "passed" ? "var(--acid)" : "var(--red)"],
                  [fullReport?.steps_passed ?? sel.steps_passed ?? 0, "PASSED", "var(--acid)"],
                  [fullReport?.steps_failed ?? sel.steps_failed ?? 0, "FAILED", "var(--red)"],
                  [fullReport?.steps_total ?? sel.steps_total ?? 0, "TOTAL", "var(--blue)"],
                  [fullReport?.locators_healed || 0, "HEALED", "var(--teal)"],
                  [Math.round((fullReport?.duration_ms || sel.duration_ms || 0) / 1000) + "s", "TIME", "var(--amber)"],
                ].map(([v, l, c], i, arr) => (
                  <div key={l} style={{ flex: 1, textAlign: "center", padding: "4px 0", borderRight: i < arr.length - 1 ? "1px solid var(--line)" : "none" }}>
                    <div style={{ fontFamily: "var(--mono)", fontSize: 20, fontWeight: 800, color: c }}>{v}</div>
                    <div style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", letterSpacing: "0.12em", marginTop: 4 }}>{l}</div>
                  </div>
                ))}
              </div>

              {/* Progress bar */}
              <div style={{ height: 6, background: "var(--bg3)" }}>
                <div style={{ height: "100%", background: sel.status === "passed" ? "var(--acid)" : "var(--red)", width: `${pct}%`, transition: "width 0.8s ease" }} />
              </div>
              <div style={{ padding: "6px 20px", fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim)" }}>
                {pct}% — {fullReport?.url || sel.url || ""}
              </div>
            </Panel>

            {/* Step results */}
            <Panel>
              <PanelHead label="Step Results" num={steps.length} dim="with locators" />
              {steps.length === 0
                ? <div style={{ padding: "32px 20px", textAlign: "center", fontFamily: "var(--mono)", fontSize: 11, color: "var(--dim)" }}>Loading steps...</div>
                : steps.map((s, i) => {
                  const ok = s.status === "passed";
                  const strat = s.strategy_used || "smart";
                  return (
                    <div key={i} style={{
                      borderBottom: "1px solid var(--line)",
                      borderLeft: `3px solid ${ok ? "var(--acid)" : "var(--red)"}`,
                      background: ok ? "transparent" : "rgba(255,77,77,0.03)",
                      padding: "12px 18px",
                    }}>
                      {/* Step header */}
                      <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
                        <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim)", width: 20 }}>#{i+1}</span>
                        <Chip color={ok ? "var(--acid)" : "var(--red)"}>{ok ? "PASS" : "FAIL"}</Chip>
                        <Chip color="var(--blue)">{(s.action||"?").toUpperCase()}</Chip>
                        <span style={{ flex: 1, fontSize: 12, color: "var(--text)", fontWeight: 500 }}>{s.target || ""}</span>
                        {s.healed && <Chip color="var(--teal)">🩹 HEALED</Chip>}
                        <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim)" }}>{s.duration_ms || 0}ms</span>
                      </div>
                      {/* Value */}
                      {s.value && (
                        <div style={{ marginTop: 6, fontFamily: "var(--mono)", fontSize: 11, color: "var(--amber)" }}>
                          → "{s.value}"
                        </div>
                      )}
                      {/* Locator row */}
                      <div style={{ display: "flex", gap: 16, marginTop: 7, flexWrap: "wrap" }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                          <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", letterSpacing: "0.1em" }}>LOCATOR</span>
                          <code style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--blue)", background: "rgba(99,102,241,0.1)", padding: "1px 6px", borderRadius: 3 }}>{s.locator_used || "—"}</code>
                        </div>
                        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                          <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", letterSpacing: "0.1em" }}>STRATEGY</span>
                          <Chip color={stratColor2[strat] || "var(--dim)"}>{strat || "—"}</Chip>
                        </div>
                      </div>
                      {/* Error */}
                      {s.error && (
                        <div style={{ marginTop: 8, padding: "8px 12px", background: "rgba(255,77,77,0.08)", border: "1px solid rgba(255,77,77,0.2)", borderRadius: 3, fontFamily: "var(--mono)", fontSize: 11, color: "var(--red)", lineHeight: 1.5 }}>
                          ✗ {s.error.split("\n")[0]}
                        </div>
                      )}
                      {/* Screenshot */}
                      {s.screenshot && (
                        <div style={{ marginTop: 8 }}>
                          <div style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", marginBottom: 4 }}>📸 FAILURE SCREENSHOT</div>
                          <img src={`http://localhost:8000/${s.screenshot.replace(/\\/g,"/")}`}
                            alt="fail" style={{ maxWidth: "100%", borderRadius: 4, border: "1px solid rgba(255,77,77,0.3)" }}
                            onError={e => e.target.style.display="none"}
                          />
                        </div>
                      )}
                    </div>
                  );
                })
              }
            </Panel>

            {/* Failed steps summary */}
            {failed_steps.length > 0 && (
              <Panel>
                <PanelHead label="Failed Steps Summary" num={failed_steps.length} />
                {failed_steps.map((s, i) => (
                  <div key={i} style={{ padding: "10px 18px", borderBottom: "1px solid var(--line)", display: "flex", gap: 10, alignItems: "flex-start" }}>
                    <Chip color="var(--red)">✗ {(s.action||"?").toUpperCase()}</Chip>
                    <div style={{ flex: 1 }}>
                      <div style={{ fontSize: 12, color: "var(--text)" }}>{s.target}</div>
                      {s.error && <div style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--red)", marginTop: 3 }}>{s.error.split("\n")[0]}</div>}
                    </div>
                  </div>
                ))}
              </Panel>
            )}

          </div>
      }
    </div>
  );
};

/* ─── LOCATORS TAB ──────────────────────────────────────────────────────── */
const stratColor = { id: "var(--acid)", "data-testid": "var(--blue)", name: "var(--amber)", placeholder: "var(--teal)", "aria-label": "var(--teal)", css: "var(--blue)", xpath: "var(--dim2)", text: "var(--amber)", smart: "var(--teal)", url: "var(--blue)" };

const LocatorsTab = () => {
  const [reports, setReports]   = useState([]);
  const [selReport, setSelReport] = useState(null);
  const [search, setSearch]     = useState("");
  const [filterStatus, setFilt] = useState("all");

  useEffect(() => {
    fetch(`${API}/runner/reports`).then(r => r.json()).then(d => {
      const rs = (d.reports || []).sort((a, b) => new Date(b.started_at||0) - new Date(a.started_at||0));
      setReports(rs);
      if (rs.length > 0 && !selReport) setSelReport(rs[0]);
    }).catch(() => {});
  }, []);

  const steps = selReport?.steps || [];
  const filtered = steps.filter(s => {
    const matchSearch = !search || (s.target||"").toLowerCase().includes(search.toLowerCase()) || (s.action||"").toLowerCase().includes(search.toLowerCase());
    const matchStatus = filterStatus === "all" || s.status === filterStatus;
    return matchSearch && matchStatus;
  });

  return (
    <div style={{ display: "grid", gridTemplateColumns: "280px 1fr", gap: 16, alignItems: "start" }}>
      {/* Left: run list */}
      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        <Panel>
          <PanelHead label="Test Runs" num={reports.length} />
          <div style={{ maxHeight: 520, overflowY: "auto" }}>
            {reports.length === 0 && (
              <div style={{ padding: "32px 16px", textAlign: "center", fontFamily: "var(--mono)", fontSize: 11, color: "var(--dim)" }}>
                No runs yet —<br/>generate and run a test
              </div>
            )}
            {reports.map((r, i) => {
              const ok = r.status === "passed";
              const sel = selReport?.run_id === r.run_id;
              return (
                <div key={i} onClick={() => setSelReport(r)} style={{
                  padding: "12px 16px", borderBottom: "1px solid var(--line)", cursor: "pointer",
                  background: sel ? (ok ? "rgba(182,255,78,0.06)" : "rgba(255,77,77,0.06)") : "transparent",
                  borderLeft: sel ? `3px solid ${ok ? "var(--acid)" : "var(--red)"}` : "3px solid transparent",
                  transition: "all 0.12s",
                }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 4 }}>
                    <span style={{ fontFamily: "var(--mono)", fontSize: 10, fontWeight: 700, color: ok ? "var(--acid)" : "var(--red)" }}>
                      {ok ? "✓ PASS" : "✗ FAIL"}
                    </span>
                    <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)" }}>
                      {r.started_at ? new Date(r.started_at).toLocaleTimeString() : ""}
                    </span>
                  </div>
                  <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--text)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                    {r.title || r.test_id}
                  </div>
                  <div style={{ display: "flex", gap: 8, marginTop: 5 }}>
                    <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--acid)" }}>{r.steps_passed || 0} passed</span>
                    {(r.steps_failed || 0) > 0 && <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--red)" }}>{r.steps_failed} failed</span>}
                    <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)" }}>{r.steps_total || 0} steps</span>
                  </div>
                </div>
              );
            })}
          </div>
        </Panel>
      </div>

      {/* Right: step detail */}
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        {!selReport ? (
          <Panel>
            <div style={{ padding: "60px 20px", textAlign: "center", fontFamily: "var(--mono)", fontSize: 12, color: "var(--dim)" }}>
              ← Select a test run to inspect its steps
            </div>
          </Panel>
        ) : (
          <>
            {/* Run summary bar */}
            <div style={{ display: "grid", gridTemplateColumns: "repeat(5,1fr)", gap: 10 }}>
              {[
                [selReport.title || "Test", "NAME", "var(--text)"],
                [selReport.steps_passed || 0, "PASSED", "var(--acid)"],
                [selReport.steps_failed || 0, "FAILED", "var(--red)"],
                [selReport.steps_total || 0, "STEPS", "var(--blue)"],
                [`${Math.round((selReport.duration_ms||0)/1000)}s`, "DURATION", "var(--amber)"],
              ].map(([v, l, c]) => (
                <Panel key={l} style={{ padding: "14px 18px" }}>
                  <div style={{ fontFamily: "var(--mono)", fontSize: l === "NAME" ? 11 : 22, fontWeight: 700, color: c, lineHeight: 1, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{v}</div>
                  <div style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", letterSpacing: "0.12em", marginTop: 6 }}>{l}</div>
                </Panel>
              ))}
            </div>

            {/* Filters */}
            <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
              <input
                value={search} onChange={e => setSearch(e.target.value)}
                placeholder="Search steps..." 
                style={{ flex: 1, padding: "8px 12px", borderRadius: 2, fontFamily: "var(--mono)", fontSize: 12 }}
              />
              {["all","passed","failed"].map(f => (
                <button key={f} onClick={() => setFilt(f)} style={{
                  padding: "8px 14px", border: `1px solid ${filterStatus===f ? "var(--acid)" : "var(--line)"}`,
                  background: filterStatus===f ? "rgba(182,255,78,0.1)" : "transparent",
                  color: filterStatus===f ? "var(--acid)" : "var(--dim)", cursor: "pointer",
                  fontFamily: "var(--mono)", fontSize: 10, letterSpacing: "0.1em", borderRadius: 2,
                }}>
                  {f.toUpperCase()}
                </button>
              ))}
            </div>

            {/* Steps table */}
            <Panel>
              <PanelHead label="Element Locators & Steps" num={filtered.length} dim={`of ${steps.length} total`} />
              {filtered.length === 0 ? (
                <div style={{ padding: "32px 20px", textAlign: "center", fontFamily: "var(--mono)", fontSize: 11, color: "var(--dim)" }}>
                  {steps.length === 0 ? "No steps recorded for this run" : "No steps match filter"}
                </div>
              ) : (
                <div style={{ overflowX: "auto" }}>
                  {/* Header */}
                  <div style={{ display: "grid", gridTemplateColumns: "32px 90px 1fr 1fr 80px 60px 70px", gap: 0, padding: "8px 16px", borderBottom: "2px solid var(--line2)", background: "var(--bg2)" }}>
                    {["#","ACTION","TARGET","LOCATOR USED","STRATEGY","STATUS","MS"].map(h => (
                      <div key={h} style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", letterSpacing: "0.12em", fontWeight: 700 }}>{h}</div>
                    ))}
                  </div>
                  {filtered.map((s, i) => {
                    const ok = s.status === "passed";
                    const strat = s.strategy_used || "smart";
                    return (
                      <div key={i} style={{
                        display: "grid", gridTemplateColumns: "32px 90px 1fr 1fr 80px 60px 70px", gap: 0,
                        padding: "10px 16px", borderBottom: "1px solid var(--line)",
                        background: ok ? "transparent" : "rgba(255,77,77,0.03)",
                        animation: `slideUp 0.15s ease ${i*0.02}s both`,
                      }}>
                        <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim)" }}>{String(i+1).padStart(2,"0")}</span>
                        <Chip color="var(--blue)" style={{ alignSelf: "center", width: "fit-content" }}>{(s.action||"?").toUpperCase()}</Chip>
                        <div style={{ paddingRight: 12 }}>
                          <div style={{ fontFamily: "var(--mono)", fontSize: 11, color: "var(--text)", lineHeight: 1.4 }}>{s.target || "—"}</div>
                          {s.value && <div style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--acid)", marginTop: 2 }}>→ {s.value}</div>}
                          {s.error && <div style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--red)", marginTop: 3, lineHeight: 1.3 }}>⚠ {s.error.split("\n")[0]}</div>}
                        </div>
                        <div style={{ paddingRight: 12 }}>
                          <div style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim2)", lineHeight: 1.4, wordBreak: "break-all" }}>{s.locator_used || "—"}</div>
                        </div>
                        <div>
                          <Chip color={stratColor[strat] || "var(--dim)"}>{strat || "—"}</Chip>
                          {s.healed && <Chip color="var(--teal)" style={{ marginTop: 3 }}>HEALED</Chip>}
                        </div>
                        <div style={{ display: "flex", alignItems: "center" }}>
                          <span style={{ fontFamily: "var(--mono)", fontSize: 11, fontWeight: 700, color: ok ? "var(--acid)" : "var(--red)" }}>
                            {ok ? "✓" : "✗"}
                          </span>
                        </div>
                        <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim2)", alignSelf: "center" }}>
                          {s.duration_ms || 0}ms
                        </span>
                      </div>
                    );
                  })}
                </div>
              )}
            </Panel>
          </>
        )}
      </div>
    </div>
  );
};

/* ─── HEALING TAB ───────────────────────────────────────────────────────── */
const HealingTab = () => {
  const [events, setEvents] = useState([]);
  const [stats, setStats]   = useState(null);
  const [reports, setReports] = useState([]);

  const loadAll = () => {
    fetch(`${API}/healing/heal-history`).then(r => r.json()).then(d => setEvents(d.events || [])).catch(() => {});
    fetch(`${API}/healing/stats`).then(r => r.json()).then(setStats).catch(() => {});
    fetch(`${API}/runner/reports`).then(r => r.json()).then(d => setReports(d.reports || [])).catch(() => {});
  };

  useEffect(() => { loadAll(); const iv = setInterval(loadAll, 5000); return () => clearInterval(iv); }, []);

  const totalRuns    = reports.length;
  const failedSteps  = reports.reduce((a, r) => a + (r.steps_failed || 0), 0);
  const passedSteps  = reports.reduce((a, r) => a + (r.steps_passed || 0), 0);
  const healedCount  = events.filter(e => e.success).length || stats?.elements_healed || 0;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>

      {/* What is Healing — explanation card */}
      <Panel>
        <PanelHead label="What is Self-Healing?" num="AI" />
        <div style={{ padding: "16px 20px", display: "flex", flexDirection: "column", gap: 10 }}>
          <div style={{ fontSize: 13, color: "var(--text)", lineHeight: 1.7 }}>
            Self-healing automatically fixes broken locators during test execution.
            When a UI element moves or changes its ID/class, the AI finds the new locator
            and updates it — so your tests keep running without manual intervention.
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 10, marginTop: 4 }}>
            {[
              ["1️⃣ Locator Fails", "A test step can't find an element — ID changed, class renamed, etc.", "var(--red)"],
              ["2️⃣ AI Scans DOM", "The AI analyses the live page and finds the best matching element", "var(--amber)"],
              ["3️⃣ Healed & Saved", "New locator is used immediately and saved for future runs", "var(--acid)"],
            ].map(([title, desc, c]) => (
              <div key={title} style={{ padding: "12px 14px", border: `1px solid ${c}33`, borderRadius: 4, borderLeft: `3px solid ${c}` }}>
                <div style={{ fontFamily: "var(--mono)", fontSize: 11, fontWeight: 700, color: c, marginBottom: 6 }}>{title}</div>
                <div style={{ fontSize: 11, color: "var(--dim2)", lineHeight: 1.5 }}>{desc}</div>
              </div>
            ))}
          </div>
        </div>
      </Panel>

      {/* Stats */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 10 }}>
        {[
          [totalRuns,   "Total Runs",       "var(--blue)"],
          [passedSteps, "Steps Passed",     "var(--acid)"],
          [failedSteps, "Steps Failed",     "var(--red)"],
          [healedCount, "Healed",           "var(--teal)"],
        ].map(([v, l, c]) => (
          <Panel key={l} style={{ padding: "16px 20px" }}>
            <div style={{ fontFamily: "var(--mono)", fontSize: 32, fontWeight: 800, color: c, lineHeight: 1 }}>{v}</div>
            <div style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", letterSpacing: "0.12em", marginTop: 8 }}>{l}</div>
          </Panel>
        ))}
      </div>

      {/* Heal Event Log */}
      <Panel>
        <PanelHead label="Heal Event Log" num={events.length} dim="auto-fixed locators" />
        {events.length === 0 ? (
          <div style={{ padding: "40px 20px", textAlign: "center" }}>
            <div style={{ fontSize: 28, marginBottom: 12 }}>🩹</div>
            <div style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--dim)", marginBottom: 8 }}>
              No healing events yet
            </div>
            <div style={{ fontSize: 11, color: "var(--dim)", lineHeight: 1.6, maxWidth: 380, margin: "0 auto" }}>
              Healing triggers when a test step fails to find an element.
              Run more tests — if a locator breaks, the AI will heal it automatically
              and it will appear here.
            </div>
          </div>
        ) : events.map((e, i) => (
          <div key={i} style={{
            display: "flex", alignItems: "center", gap: 14,
            padding: "12px 20px", borderBottom: "1px solid var(--line)",
            borderLeft: "3px solid var(--teal)",
            animation: `slideUp 0.2s ease ${i * 0.02}s both`
          }}>
            <div style={{ flex: 1 }}>
              <div style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--text)", fontWeight: 600 }}>
                {e.element_key}
              </div>
              <div style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 5, flexWrap: "wrap" }}>
                <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim)" }}>FAILED:</span>
                <code style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--red)", background: "rgba(255,77,77,0.1)", padding: "1px 6px", borderRadius: 3 }}>
                  {e.failed_locator}
                </code>
                <span style={{ color: "var(--dim)" }}>→</span>
                <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--dim)" }}>HEALED:</span>
                <code style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--acid)", background: "rgba(182,255,78,0.1)", padding: "1px 6px", borderRadius: 3 }}>
                  {e.new_locator || e.healed_locator}
                </code>
              </div>
              <div style={{ display: "flex", gap: 10, marginTop: 5 }}>
                <Chip color="var(--red)">{e.failed_strategy}</Chip>
                <span style={{ color: "var(--dim)", fontSize: 11 }}>→</span>
                <Chip color="var(--acid)">{e.healed_strategy || e.new_strategy}</Chip>
              </div>
            </div>
            <div style={{ textAlign: "right", flexShrink: 0 }}>
              <div style={{ fontFamily: "var(--mono)", fontSize: 18, fontWeight: 800, color: "var(--teal)" }}>
                {Math.round((e.confidence || 0) * 100)}%
              </div>
              <div style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)" }}>CONFIDENCE</div>
              <Chip color="var(--teal)" style={{ marginTop: 4 }}>{e.method || "AI"}</Chip>
            </div>
          </div>
        ))}
      </Panel>
    </div>
  );
};


/* ─── AI ASSISTANT CHATBOT ──────────────────────────────────────────────── */
const AIAssistant = () => {
  const [open, setOpen]       = useState(false);
  const [msgs, setMsgs]       = useState([
    { role: "ai", text: "Hi! I'm your AI test assistant 🤖 I can help you:\n• Fix test failures\n• Write better prompts\n• Explain locators & healing\n• Debug issues\n\nWhat do you need help with?" }
  ]);
  const [input, setInput]     = useState("");
  const [loading, setLoading] = useState(false);
  const [unread, setUnread]   = useState(0);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [msgs]);

  useEffect(() => {
    if (!open && msgs.length > 1) setUnread(u => u + 1);
  }, [msgs.length]);

  const openChat = () => { setOpen(true); setUnread(0); };

  const send = async () => {
    const text = input.trim();
    if (!text || loading) return;
    setInput("");
    setMsgs(p => [...p, { role: "user", text }]);
    setLoading(true);

    try {
      // Call backend which uses Groq API
      const chatHistory = msgs
        .filter(m => m.role === "user" || (m.role === "ai" && msgs.indexOf(m) > 0))
        .map(m => ({ role: m.role === "ai" ? "assistant" : "user", content: m.text }));

      const response = await fetch(`${API}/assistant/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          messages: [...chatHistory, { role: "user", content: text }]
        })
      });

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || "Backend error");
      }
      const data = await response.json();
      const reply = data.reply || "Sorry, I could not get a response.";
      setMsgs(p => [...p, { role: "ai", text: reply }]);
    } catch (e) {
      setMsgs(p => [...p, { role: "ai", text: `⚠ Error: ${e.message}

Tip: Make sure the backend is running at http://localhost:8000` }]);
    }
    setLoading(false);
  };

  const quickPrompts = [
    "Why did my test fail?",
    "How to write a login test prompt?",
    "What is self-healing?",
    "Fix element not found error",
    "Explain BDD step definitions",
  ];

  const formatText = (text) => {
    return text.split("\n").map((line, i) => (
      <span key={i}>
        {line.startsWith("•") || line.startsWith("-")
          ? <span style={{ color: "var(--acid)" }}>{line}</span>
          : line.startsWith("#") || line.startsWith("✓") || line.startsWith("→")
          ? <span style={{ color: "var(--teal)" }}>{line}</span>
          : line.startsWith("⚠") || line.startsWith("✗")
          ? <span style={{ color: "var(--red)" }}>{line}</span>
          : <span>{line}</span>
        }
        {i < text.split("\n").length - 1 && <br />}
      </span>
    ));
  };

  return (
    <div style={{ position: "fixed", bottom: 24, right: 24, zIndex: 9999, display: "flex", flexDirection: "column", alignItems: "flex-end", gap: 12 }}>

      {/* Chat window */}
      {open && (
        <div style={{
          width: 380, height: 560, display: "flex", flexDirection: "column",
          background: "var(--bg1)", border: "1px solid var(--line2)",
          borderRadius: 12, overflow: "hidden",
          boxShadow: "0 24px 80px rgba(0,0,0,0.7)",
          animation: "slideUp 0.2s ease",
        }}>
          {/* Header */}
          <div style={{ padding: "14px 18px", background: "var(--bg2)", borderBottom: "1px solid var(--line)", display: "flex", alignItems: "center", gap: 10, flexShrink: 0 }}>
            <div style={{ width: 32, height: 32, borderRadius: "50%", background: "linear-gradient(135deg,var(--acid),var(--teal))", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 16, flexShrink: 0 }}>🤖</div>
            <div style={{ flex: 1 }}>
              <div style={{ fontFamily: "var(--mono)", fontSize: 12, fontWeight: 700, color: "var(--text)" }}>AI Test Assistant</div>
              <div style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--acid)", letterSpacing: "0.1em" }}>● ONLINE</div>
            </div>
            <button onClick={() => setMsgs([msgs[0]])} style={{ background: "none", border: "none", color: "var(--dim)", cursor: "pointer", fontSize: 11, fontFamily: "var(--mono)" }}>CLEAR</button>
            <button onClick={() => setOpen(false)} style={{ background: "none", border: "none", color: "var(--dim)", cursor: "pointer", fontSize: 18, lineHeight: 1 }}>×</button>
          </div>

          {/* Messages */}
          <div style={{ flex: 1, overflowY: "auto", padding: 14, display: "flex", flexDirection: "column", gap: 10 }}>
            {msgs.map((m, i) => (
              <div key={i} style={{ display: "flex", justifyContent: m.role === "user" ? "flex-end" : "flex-start" }}>
                <div style={{
                  maxWidth: "85%", padding: "10px 14px", borderRadius: m.role === "user" ? "12px 12px 2px 12px" : "12px 12px 12px 2px",
                  background: m.role === "user" ? "var(--acid)" : "var(--bg2)",
                  color: m.role === "user" ? "#000" : "var(--text)",
                  fontFamily: "var(--mono)", fontSize: 12, lineHeight: 1.7,
                  border: m.role === "ai" ? "1px solid var(--line)" : "none",
                }}>
                  {m.role === "ai" ? formatText(m.text) : m.text}
                </div>
              </div>
            ))}
            {loading && (
              <div style={{ display: "flex", justifyContent: "flex-start" }}>
                <div style={{ padding: "10px 14px", borderRadius: "12px 12px 12px 2px", background: "var(--bg2)", border: "1px solid var(--line)" }}>
                  <div style={{ display: "flex", gap: 4 }}>
                    {[0,1,2].map(i => (
                      <div key={i} style={{ width: 7, height: 7, borderRadius: "50%", background: "var(--acid)", animation: `blink 1s step-end infinite ${i*0.3}s` }} />
                    ))}
                  </div>
                </div>
              </div>
            )}
            <div ref={endRef} />
          </div>

          {/* Quick prompts */}
          {msgs.length <= 2 && (
            <div style={{ padding: "8px 14px", borderTop: "1px solid var(--line)", display: "flex", gap: 6, flexWrap: "wrap", flexShrink: 0, background: "var(--bg2)" }}>
              {quickPrompts.map(q => (
                <button key={q} onClick={() => { setInput(q); }} style={{
                  padding: "4px 10px", border: "1px solid var(--line2)", borderRadius: 20,
                  background: "transparent", color: "var(--dim2)", cursor: "pointer",
                  fontFamily: "var(--mono)", fontSize: 9, transition: "all 0.12s",
                  whiteSpace: "nowrap",
                }}
                onMouseEnter={e => { e.target.style.borderColor = "var(--acid)"; e.target.style.color = "var(--acid)"; }}
                onMouseLeave={e => { e.target.style.borderColor = "var(--line2)"; e.target.style.color = "var(--dim2)"; }}
                >{q}</button>
              ))}
            </div>
          )}

          {/* Input */}
          <div style={{ padding: "10px 14px", borderTop: "1px solid var(--line)", display: "flex", gap: 8, flexShrink: 0, background: "var(--bg)" }}>
            <input
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => e.key === "Enter" && !e.shiftKey && (e.preventDefault(), send())}
              placeholder="Ask anything about test automation..."
              style={{ flex: 1, padding: "9px 12px", borderRadius: 6, fontFamily: "var(--mono)", fontSize: 11, background: "var(--bg1)", border: "1px solid var(--line2)", color: "var(--text)" }}
            />
            <button onClick={send} disabled={loading || !input.trim()} style={{
              padding: "9px 16px", borderRadius: 6, background: "var(--acid)", border: "none",
              color: "#000", cursor: "pointer", fontFamily: "var(--mono)", fontSize: 11, fontWeight: 700,
              opacity: loading || !input.trim() ? 0.5 : 1, transition: "opacity 0.12s",
            }}>⬆</button>
          </div>
        </div>
      )}

      {/* FAB Button */}
      <button onClick={open ? () => setOpen(false) : openChat} style={{
        width: 56, height: 56, borderRadius: "50%",
        background: open ? "var(--bg2)" : "linear-gradient(135deg, var(--acid), #00c9a7)",
        border: open ? "1px solid var(--line2)" : "none",
        cursor: "pointer", fontSize: open ? 20 : 24,
        boxShadow: open ? "none" : "0 8px 32px rgba(182,255,78,0.35)",
        display: "flex", alignItems: "center", justifyContent: "center",
        transition: "all 0.2s", position: "relative",
        animation: open ? "none" : "pulse 2s ease-in-out infinite",
      }}>
        {open ? "×" : "🤖"}
        {!open && unread > 0 && (
          <div style={{
            position: "absolute", top: -4, right: -4,
            width: 18, height: 18, borderRadius: "50%",
            background: "var(--red)", color: "#fff",
            fontSize: 9, fontWeight: 700, fontFamily: "var(--mono)",
            display: "flex", alignItems: "center", justifyContent: "center",
          }}>{unread}</div>
        )}
      </button>
    </div>
  );
};

/* ─── APP ROOT ──────────────────────────────────────────────────────────── */
export default function App() {
  const [tab, setTab]     = useState("Generate");
  const [stats, setStats] = useState({ total_test_runs: 0, passed_runs: 0, failed_runs: 0, total_elements_tracked: 0, elements_healed: 0, total_heals: 0 });
  const [tick, setTick]   = useState(0);
  const [genState, setGenState] = useState({
    genMode: "generate", url: "https://", urlError: "", prompt: "",
    appType: "web", framework: "bdd", status: null, result: null,
    logs: [], preview: null,
  });
  const tabs = ["Generate", "Reports", "Inspector", "Healing"];

  useEffect(() => {
    fetch(`${API}/healing/stats`).then(r => r.json()).then(d => setStats(p => ({ ...p, ...d }))).catch(() => {});
    fetch(`${API}/runner/reports`).then(r => r.json()).then(d => {
      const rs = d.reports || [];
      setStats(p => ({ ...p, total_test_runs: rs.length, passed_runs: rs.filter(r => r.status === "passed").length, failed_runs: rs.filter(r => r.status === "failed").length }));
    }).catch(() => {});
  }, [tick]);

  const content = {
    Generate: <GenerateTab onRefresh={() => setTick(t => t + 1)} genState={genState} setGenState={setGenState} />,
    Reports:  <ReportsTab />,
    Inspector: <LocatorsTab />,
    Healing:  <HealingTab />,
  };

  const tabIcons = { Generate: "⚡", Reports: "📊", Inspector: "🔍", Healing: "🩹" };

  return (
    <>
      <Style />
      <div style={{ minHeight: "100vh", display: "flex" }}>

        {/* ── SIDEBAR ── */}
        <aside style={{
          width: 220, flexShrink: 0, background: "var(--bg1)",
          borderRight: "1px solid var(--line)", display: "flex",
          flexDirection: "column", position: "sticky", top: 0, height: "100vh", overflowY: "auto",
        }}>
          {/* Logo */}
          <div style={{ padding: "20px 18px 16px", borderBottom: "1px solid var(--line)" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 8 }}>
              <div style={{ width: 32, height: 32, background: "var(--acid)", borderRadius: 3, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 16, color: "#0a0a0b", fontWeight: 700, flexShrink: 0 }}>⚗</div>
              <div>
                <div style={{ fontFamily: "var(--mono)", fontSize: 11, fontWeight: 700, letterSpacing: "0.08em", color: "var(--text)", lineHeight: 1.2 }}>AGENTIC TEST</div>
                <div style={{ fontFamily: "var(--mono)", fontSize: 8, color: "var(--dim)", letterSpacing: "0.08em", marginTop: 2 }}>AI · SELF-HEALING</div>
              </div>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 6, marginTop: 10 }}>
              <Dot color="var(--acid)" pulse />
              <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--acid)", letterSpacing: "0.1em" }}>ONLINE :8000</span>
            </div>
          </div>

          {/* Nav items */}
          <nav style={{ padding: "10px 10px", flex: 1 }}>
            <div style={{ fontFamily: "var(--mono)", fontSize: 8, color: "var(--dim)", letterSpacing: "0.15em", padding: "8px 8px 4px" }}>NAVIGATION</div>
            {tabs.map((t, i) => (
              <button key={t} onClick={() => setTab(t)} style={{
                width: "100%", display: "flex", alignItems: "center", gap: 10,
                padding: "10px 12px", marginBottom: 2, borderRadius: 4,
                background: tab === t ? "rgba(182,255,78,0.1)" : "transparent",
                border: tab === t ? "1px solid rgba(182,255,78,0.25)" : "1px solid transparent",
                cursor: "pointer", textAlign: "left", transition: "all 0.12s",
              }}>
                <span style={{ fontSize: 14, width: 20, textAlign: "center", flexShrink: 0 }}>{tabIcons[t]}</span>
                <div style={{ flex: 1 }}>
                  <div style={{ fontFamily: "var(--mono)", fontSize: 10, fontWeight: 700, letterSpacing: "0.08em", color: tab === t ? "var(--acid)" : "var(--dim2)", textTransform: "uppercase" }}>{t}</div>
                </div>

              </button>
            ))}
          </nav>

          {/* Stats block */}
          <div style={{ padding: "14px 14px 20px", borderTop: "1px solid var(--line)" }}>
            <div style={{ fontFamily: "var(--mono)", fontSize: 8, color: "var(--dim)", letterSpacing: "0.15em", marginBottom: 10 }}>STATISTICS</div>
            {[
              [stats.total_test_runs, "RUNS", "var(--dim2)"],
              [stats.passed_runs, "PASSED", "var(--acid)"],
              [stats.failed_runs, "FAILED", "var(--red)"],
              [stats.total_elements_tracked, "ELEMENTS", "var(--blue)"],
              [stats.elements_healed, "HEALED", "var(--teal)"],
            ].map(([v, l, c]) => (
              <div key={l} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "5px 0", borderBottom: "1px solid var(--line)" }}>
                <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", letterSpacing: "0.1em" }}>{l}</span>
                <span style={{ fontFamily: "var(--mono)", fontSize: 13, fontWeight: 700, color: c }}>{v}</span>
              </div>
            ))}
          </div>
        </aside>

        {/* ── MAIN CONTENT ── */}
        <div style={{ flex: 1, display: "flex", flexDirection: "column", minWidth: 0 }}>
          {/* Top bar */}
          <div style={{ height: 48, background: "var(--bg1)", borderBottom: "1px solid var(--line)", display: "flex", alignItems: "center", padding: "0 24px", gap: 10, flexShrink: 0 }}>
            <span style={{ fontFamily: "var(--mono)", fontSize: 14 }}>{tabIcons[tab]}</span>
            <span style={{ fontFamily: "var(--mono)", fontSize: 11, fontWeight: 700, letterSpacing: "0.1em", color: "var(--text)" }}>{tab.toUpperCase()}</span>
            <span style={{ fontFamily: "var(--mono)", fontSize: 9, color: "var(--dim)", marginLeft: 4 }}>/ {tabs.indexOf(tab) + 1} of {tabs.length}</span>
          </div>

          <main style={{ flex: 1, padding: "22px 28px", overflowY: "auto" }}>
            <div style={{ maxWidth: 1300 }}>
              {Object.entries(content).map(([key, node]) => (
                <div key={key} style={{ display: key === tab ? "block" : "none" }}>
                  {node}
                </div>
              ))}
            </div>
          </main>
        </div>
      </div>
      <AIAssistant />
    </>
  );
}

