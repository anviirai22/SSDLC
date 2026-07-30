import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import { ShieldCheck, Loader2, Trash2, Play, History, Sparkles } from "lucide-react";

export const Route = createFileRoute("/")({
  component: Index,
});

type Severity = "Critical" | "High" | "Medium" | "Low";
type Source = "Both Models" | "Gemini Only" | "NVIDIA Only";

interface Threat {
  id: string;
  severity: Severity;
  category: string;
  description: string;
  source: Source;
  reasoning?: string;
  impact?: string;
  mitigation?: string;
}
interface Requirement {
  id: string;
  text: string;
}
interface SemgrepFinding {
  rule: string;
  title: string;
  severity: string;
  description: string;
  recommendation: string;
  message: string;
  occurrences: number;
}
interface AttackStep {
  id: string;
  title: string;
  description: string;
  stage: string;
  severity: string;
}
interface AnalyzeResponse {
  consensus_threats: Threat[];
  unique_threats: Threat[];
  attack_chain: AttackStep[];
  requirements: Requirement[];
  semgrep: SemgrepFinding[];
}
interface HistoryItem {
  id: string;
  story: string;
  criteria: string[];
  result: AnalyzeResponse;
  timestamp: number;
}

const EXAMPLES: Record<string, { story: string; criteria: string[] }> = {
  "Exam System": {
    story:
      "As a university student, I want to securely access and take only the online exams I am eligible for within the scheduled exam window, with my answers auto-saved and submitted reliably, so that I can complete university assessments fairly without losing progress due to timing, access, or network issues.",
    criteria: [
      "Student is authenticated and eligible based on course, semester, enrollment",
      "System blocks access if not eligible or exam window is not active",
      "Answers are auto-saved with timestamp and save status",
      "Timer auto-submits when it reaches zero",
      "Prevents duplicate attempts unless authorized reattempt is granted",
    ],
  },
  "User Registration": {
    story:
      "As a new user, I want to register for an account with my email and password so that I can access the platform.",
    criteria: [
      "User provides a valid email and strong password",
      "System sends an email verification link",
      "Account is created only after email verification",
    ],
  },
  "Password Reset": {
    story:
      "As a registered user, I want to reset my password via email so that I can regain access if I forget it.",
    criteria: [
      "User submits their email address to request a reset token",
      "System emails a time-bound reset link",
      "User sets a new password after clicking the link",
    ],
  },
  "Wallet Transfer": {
    story:
      "As a wallet user, I want to transfer funds to another user so that I can pay them instantly.",
    criteria: [
      "User specifies recipient and amount",
      "System validates balance and recipient",
      "Transfer is recorded in the ledger and both users are notified",
    ],
  },
};

const STATUS_STEPS = [
  "Analyzing with Gemini...",
  "Analyzing with NVIDIA...",
  "Merging threats...",
  "Done!",
];

const HISTORY_KEY = "tamac.history.v1";

// ============================================================
// STYLE FUNCTIONS
// ============================================================

function severityStyle(sev: Severity): string {
  switch (sev) {
    case "Critical":
      return "bg-[#FC8181] text-white";
    case "High":
      return "bg-[#ED8936] text-white";
    case "Medium":
      return "bg-[#ECC94B] text-[#2D3748]";
    case "Low":
      return "bg-[#48BB78] text-white";
  }
}

function sourceStyle(src: Source): string {
  if (src === "Both Models") return "bg-[#48BB78]/15 text-[#276749] border border-[#48BB78]/30";
  return "bg-[#ED8936]/15 text-[#9C4221] border border-[#ED8936]/30";
}

// ============================================================
// MAIN COMPONENT
// ============================================================

function Index() {
  const [story, setStory] = useState("");
  const [criteria, setCriteria] = useState<string[]>(["", "", ""]);
  const [example, setExample] = useState("");
  const [jiraKey, setJiraKey] = useState("");
  const [sprintStories, setSprintStories] = useState<any[]>([]);
  const [manualStories, setManualStories] = useState([
  {
    key: "MANUAL-1",
    story: "",
    criteria: ["", "", ""]
  }
  ]);
  const [loading, setLoading] = useState(false);
  const [stepIdx, setStepIdx] = useState(0);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [history, setHistory] = useState<HistoryItem[]>([]);


  // ============================================================
  // SAFE ACCESS HELPER
  // ============================================================
  
  const safeArray = <T,>(value: T[] | undefined): T[] => {
    return Array.isArray(value) ? value : [];
  };

  // ============================================================
  // LOAD HISTORY
  // ============================================================

  useEffect(() => {
    try {
      const raw = localStorage.getItem(HISTORY_KEY);
      if (raw) setHistory(JSON.parse(raw));
    } catch {}
  }, []);

  // ============================================================
  // PROGRESS STEPS
  // ============================================================

  useEffect(() => {
    if (!loading) return;
    setStepIdx(0);
    setProgress(5);
    const intervals: ReturnType<typeof setTimeout>[] = [];
    STATUS_STEPS.forEach((_, i) => {
      intervals.push(
        setTimeout(() => {
          setStepIdx(i);
          setProgress(Math.min(95, (i + 1) * 25));
        }, i * 550),
      );
    });
    return () => intervals.forEach(clearTimeout);
  }, [loading]);

  // ============================================================
  // TOTALS - WITH SAFE ACCESS
  // ============================================================

  const totals = useMemo(() => {
    if (!result) return { total: 0, high: 0, low: 0 };
    const high = safeArray(result.consensus_threats);
    const low = safeArray(result.unique_threats);
    return {
      total: high.length + low.length,
      high: high.length,
      low: low.length,
    };
  }, [result]);

  // ============================================================
  // HANDLER FUNCTIONS
  // ============================================================

  function updateCriterion(i: number, v: string) {
    setCriteria((prev) => prev.map((c, idx) => (idx === i ? v : c)));
  }

  function updateManualStory(index: number, value: string) {
  setManualStories(prev =>
    prev.map((s, i) =>
      i === index
        ? { ...s, story: value }
        : s
    )
  );
}

function updateManualCriterion(
  storyIndex: number,
  criterionIndex: number,
  value: string
) {
  setManualStories(prev =>
    prev.map((story, i) =>
      i === storyIndex
        ? {
            ...story,
            criteria: story.criteria.map((c, j) =>
              j === criterionIndex ? value : c
            )
          }
        : story
    )
  );
}

function addManualStory() {
  setManualStories(prev => [
    ...prev,
    {
      key: `MANUAL-${prev.length + 1}`,
      story: "",
      criteria: ["", "", ""]
    }
  ]);
}

function removeManualStory(index: number) {
  setManualStories(prev =>
    prev.filter((_, i) => i !== index)
  );
}

  function loadExample(name: string) {
    setExample(name);
    const ex = EXAMPLES[name];
    if (!ex) return;
    setStory(ex.story);
    const padded = [...ex.criteria];
    while (padded.length < 3) padded.push("");
    setCriteria(padded);
  }

  function clearAll() {
    setStory("");
    setCriteria(["", "", ""]);
    setExample("");
    setResult(null);
    setError(null);
  }

  async function fetchFromJira() {
    try {

        setError(null);
        const res = await fetch(
          `http://localhost:5000/api/jira/${jiraKey}`
      );

        if (!res.ok)
            throw new Error("Failed to fetch Jira issue");

        const issue = await res.json();

        // Show the fetched story in the UI
        //setStory(issue.story);

        // Populate acceptance criteria (if any)
        //setCriteria(issue.criteria || []);

        // Add the story to the sprint list
        setSprintStories(prev => [...prev, issue]);


    }
    catch(e){

        setError(
            e instanceof Error
            ? e.message
            : "Failed to fetch Jira"
        );
    }
}
async function fetchSprintStories() {
  try {
    setError(null);
    const sprintName = "SPRINT-1";

    const res = await fetch(
      `http://localhost:5000/api/jira/sprint/${sprintName}`);

    if (!res.ok)
      throw new Error("Failed to fetch sprint stories");

    const stories = await res.json();
    console.log("Sprint stories:", stories);

    
    setSprintStories(stories.stories);
    

  } catch (e) {
    setError(
      e instanceof Error
        ? e.message
        : "Failed to fetch sprint"
    );
  }
}

  // ============================================================
  // ANALYZE FUNCTION - DIRECT FLASK CALL
  // ============================================================

  async function analyze() {
    setError(null);
    if (sprintStories.length === 0) {
      setError("Please add at least one story to the sprint.");
      return;
    }
    setLoading(true);
    setResult(null);
    const started = Date.now();
    try {
      // ✅ DIRECT CALL TO FLASK (bypasses Lovable proxy)
      const FLASK_URL = "http://localhost:5000/api/analyze_sprint";
      
      console.log("📡 Sending request to Flask:", FLASK_URL);
      
      const res = await fetch(FLASK_URL, {
        method: "POST",
        headers: { 
          "Content-Type": "application/json",
          "Accept": "application/json"
        },
        body: JSON.stringify({
          sprint: "SPRINT-1",
          stories: sprintStories,
          // story: story.trim(),
          // criteria: criteria.map((c) => c.trim()).filter(Boolean),
        }),
      });
      
      console.log("📊 Response status:", res.status);
      
      if (!res.ok) {
        let errorDetail = "";
        try {
          const errorData = await res.json();
          errorDetail = errorData.error || errorData.message || JSON.stringify(errorData);
        } catch {
          errorDetail = await res.text();
        }
        throw new Error(`Request failed: ${res.status} - ${errorDetail}`);
      }
      
      const raw = await res.json();
      console.log("📊 Data received:", raw);
      
      // ============================================================
      // SAFE DATA EXTRACTION
      // ============================================================
      
      let data: AnalyzeResponse = {
        consensus_threats: safeArray(raw.consensus_threats || raw.results?.consensus_threats || []),
        unique_threats: safeArray(raw.unique_threats || raw.results?.unique_threats || []),
        attack_chain: safeArray(raw.attack_chain || raw.results?.attack_chain || []),
        requirements: safeArray(raw.requirements || raw.results?.requirements || []),
        semgrep: safeArray(raw.semgrep || raw.results?.semgrep || []),
      };
      
      // ============================================================
      // ✅ FIX: Move Critical/High threats from low to high if needed
      // ============================================================
      
      if (data.consensus_threats.length === 0 && data.unique_threats.length > 0) {
        const critical = data.unique_threats.filter(t => t.severity === 'Critical');
        const high = data.unique_threats.filter(t => t.severity === 'High');
        
        if (critical.length > 0 || high.length > 0) {
          data.consensus_threats = [...critical, ...high];
          data.unique_threats = data.unique_threats.filter(t => 
            t.severity !== 'Critical' && t.severity !== 'High'
          );
          console.log(`✅ Moved ${data.consensus_threats.length} threats to CONSENSUS confidence`);
        }
      }
      
      // Ensure "Done!" step is visible
      const elapsed = Date.now() - started;
      const minMs = STATUS_STEPS.length * 550;
      if (elapsed < minMs) await new Promise((r) => setTimeout(r, minMs - elapsed));
      setProgress(100);
      setStepIdx(STATUS_STEPS.length - 1);
      setResult(data);

      // Save to history
      const item: HistoryItem = {
        id: crypto.randomUUID(),
        story: `${sprintStories.length} Jira Stories`,
        criteria: [],
        result: data,
        timestamp: Date.now(),
      };
      const next = [item, ...history].slice(0, 25);
      setHistory(next);
      try {
        localStorage.setItem(HISTORY_KEY, JSON.stringify(next));
      } catch {}
      
    } catch (e) {
      const errorMsg = e instanceof Error ? e.message : "Analysis failed";
      console.error("❌ Error:", errorMsg);
      setError(errorMsg);
    } finally {
      setLoading(false);
    }
  }

  // ============================================================
  // HISTORY FUNCTIONS
  // ============================================================

  function loadHistory(h: HistoryItem) {
    setStory(h.story);
    const padded = [...h.criteria];
    while (padded.length < 3) padded.push("");
    setCriteria(padded);
    setResult(h.result);
    setError(null);
    if (typeof window !== "undefined") {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  }

  function clearHistory() {
    setHistory([]);
    try {
      localStorage.removeItem(HISTORY_KEY);
    } catch {}
  }

  // ============================================================
  // SAFE RENDER HELPERS
  // ============================================================

  const highThreats = safeArray(result?.consensus_threats);
  const lowThreats = safeArray(result?.unique_threats);
  const attackChain = safeArray(result?.attack_chain); 
  const reqs = safeArray(result?.requirements);
  const semgrepFindings = safeArray(result?.semgrep);

  // ============================================================
  // RENDER
  // ============================================================

  return (
    <div className="min-h-screen" style={{ backgroundColor: "#F7FAFC" }}>
      <header style={{ backgroundColor: "#2D3748" }} className="text-white">
        <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6 sm:py-8">
          <div className="flex items-center gap-3">
            <div className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-white/10">
              <ShieldCheck className="h-6 w-6" />
            </div>
            <div className="min-w-0">
              <h1 className="truncate text-xl font-semibold sm:text-2xl">
                TAMAC Framework
              </h1>
              <p className="truncate text-xs text-white/70 sm:text-sm">
                Threat-Aware Multi-Agent Consensus · Automated STRIDE modeling for Agile stories
              </p>
            </div>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        {/* Input */}
        <section className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5 sm:p-6">
          <div className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 sm:flex sm:justify-between">
            <h2 className="truncate text-lg font-semibold text-[#2D3748]">User Story Input</h2>
            <div className="mt-4 flex gap-2">
              <input
                value={jiraKey}
                onChange={(e) => setJiraKey(e.target.value)}
                placeholder="Jira Issue (e.g. SS-2)"
                className="flex-1 rounded-lg border border-gray-200 px-3 py-2"
              />

              <button
                onClick={fetchFromJira}
                className="rounded-lg bg-[#4299E1] px-4 py-2 text-white"
              >
                Fetch from Jira
              </button>
              <button
                onClick={fetchSprintStories}
                className="rounded-lg bg-[#48BB78] px-4 py-2 text-white"
              >
                Fetch Sprint Stories
              </button>

            </div>
            {sprintStories.length > 0 && (

            <div className="mt-4">

              <h4 className="font-semibold">
                Sprint Stories
              </h4>

              <ul className="space-y-2">

              {sprintStories.map((story,index)=>(

              <li
                  key={story.key}
                  className="flex justify-between items-center border rounded-lg p-2"
              >

                  <span>{story.key}</span>

                  <button
                      onClick={() =>
                          setSprintStories(prev =>
                              prev.filter((_,i)=>i!==index)
                          )
                      }
                      className="text-red-500"
                  >
                      Remove
                  </button>

              </li>

              ))}

              </ul>

            </div>

          )}
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-[#4299E1]" />
              <select
                value={example}
                onChange={(e) => loadExample(e.target.value)}
                className="rounded-md border border-gray-200 bg-white px-2 py-1.5 text-sm text-[#2D3748] focus:outline-none focus:ring-2 focus:ring-[#4299E1]"
              >
                <option value="">Load example…</option>
                {Object.keys(EXAMPLES).map((k) => (
                  <option key={k} value={k}>
                    {k}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="mt-6 rounded-xl border border-gray-200 p-4">

        <h3 className="font-semibold text-[#2D3748]">
          Add Manual Story
        </h3>

        <textarea
          value={story}
          onChange={(e) => setStory(e.target.value)}
          rows={4}
          placeholder="Enter a user story..."
          className="mt-3 w-full rounded-lg border border-gray-200 bg-[#F7FAFC] p-3"
        />

        <div className="mt-4 space-y-2">
          {criteria.map((c, i) => (
            <input
              key={i}
              value={c}
              onChange={(e) => updateCriterion(i, e.target.value)}
              placeholder={`Acceptance Criterion ${i + 1}`}
              className="w-full rounded-lg border border-gray-200 p-2"
            />
          ))}
        </div>

        <button
          className="mt-4 rounded-lg bg-[#48BB78] px-4 py-2 text-white"
          onClick={() => {

            if (!story.trim()) return;

           setSprintStories(prev => {
            const newStory = {
              key: `MANUAL-${prev.length + 1}`,
              story: story,
              criteria: criteria.filter(c => c.trim())
            };

            // Prevent duplicate keys
            if (prev.some(s => s.key === newStory.key)) {
              return prev;
            }

            return [...prev, newStory];
          });

            setStory("");
            setCriteria(["", "", ""]);
          }}
        >
          Add Story to Sprint
        </button>

      </div>

          {error && (
            <div className="mt-4 rounded-md border border-[#FC8181]/40 bg-[#FC8181]/10 px-3 py-2 text-sm text-[#9B2C2C]">
              <strong>Error:</strong> {error}
            </div>
          )}

          <div className="mt-5 flex flex-wrap gap-2">
            <button
              onClick={analyze}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-lg bg-[#2D3748] px-4 py-2 text-sm font-medium text-white shadow-sm transition hover:bg-[#1A202C] disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Play className="h-4 w-4" />
              )}
              {loading ? "Analyzing…" : "Analyze Sprint"}
            </button>
            <button
              onClick={clearAll}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-lg border border-gray-200 bg-white px-4 py-2 text-sm font-medium text-[#4A5568] hover:bg-gray-50 disabled:opacity-60"
            >
              <Trash2 className="h-4 w-4" /> Clear All
            </button>
          </div>
        </section>

        {/* Processing */}
        {loading && (
          <section className="mt-6 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5 sm:p-6">
            <div className="flex items-center gap-3">
              <Loader2 className="h-5 w-5 animate-spin text-[#4299E1]" />
              <p className="text-sm font-medium text-[#2D3748]">
                {STATUS_STEPS[stepIdx]}
              </p>
            </div>
            <div className="mt-3 h-2 w-full overflow-hidden rounded-full bg-gray-100">
              <div
                className="h-full rounded-full bg-[#4299E1] transition-all duration-500"
                style={{ width: `${progress}%` }}
              />
            </div>
            <ul className="mt-3 grid gap-1 text-xs text-[#4A5568] sm:grid-cols-4">
              {STATUS_STEPS.map((s, i) => (
                <li
                  key={s}
                  className={i <= stepIdx ? "text-[#2D3748]" : "text-gray-400"}
                >
                  {i < stepIdx ? "✓ " : i === stepIdx ? "• " : "· "}
                  {s.replace("...", "")}
                </li>
              ))}
            </ul>
          </section>
        )}

        {/* Results */}
        {result && !loading && (
          <section className="mt-6 space-y-6">
            {/* Stats */}
            <div className="grid gap-4 sm:grid-cols-3">
              <StatCard label="Total Threats" value={totals.total} accent="#2D3748" />
              <StatCard label="Consensus Threats" value={totals.high} accent="#48BB78" />
              <StatCard label="Single Model Threats" value={totals.low} accent="#ED8936" />
            </div>

            {/* High confidence */}
            <div
              className="rounded-2xl p-5 shadow-sm ring-1 ring-black/5 sm:p-6"
              style={{ backgroundColor: "var(--tint-green)" }}
            >
              <div className="mb-3 flex items-center justify-between gap-3">
                <h3 className="text-base font-semibold text-[#276749]">
                  Consensus Threats
                </h3>
                <span className="rounded-full bg-[#48BB78] px-2 py-0.5 text-xs font-medium text-white">
                  Gemini + NVIDIA
                </span>
              </div>
              {highThreats.length === 0 ? (
                <p className="text-sm text-[#4A5568]">No consensus threats identified.</p>
              ) : (
                <ul className="grid gap-3">
                  {highThreats.map((t) => (
                    <ThreatRow key={t.id} threat={t} />
                  ))}
                </ul>
              )}
            </div>

            {/* Low confidence */}
            <div
              className="rounded-2xl p-5 shadow-sm ring-1 ring-black/5 sm:p-6"
              style={{ backgroundColor: "var(--tint-orange)" }}
            >
              <div className="mb-3 flex items-center justify-between gap-3">
                <h3 className="text-base font-semibold text-[#9C4221]">
                  Divergent Threats
                </h3>
                <span className="rounded-full bg-[#ED8936] px-2 py-0.5 text-xs font-medium text-white">
                  Single Model Detection
                </span>
              </div>
              {lowThreats.length === 0 ? (
                <p className="text-sm text-[#4A5568]">No divergent threats — models agree.</p>
              ) : (
                <ul className="grid gap-3">
                  {lowThreats.map((t) => (
                    <ThreatRow key={t.id} threat={t} />
                  ))}
                </ul>
              )}
            </div>
            {/* Attack Chain */}
            <div className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5 sm:p-6">
              <h3 className="mb-4 text-base font-semibold text-[#2D3748]">
                Attack Chain
              </h3>

              {attackChain.length === 0 ? (
                <p className="text-sm text-gray-500">
                  No attack chain generated.
                </p>
              ) : (
                <div className="space-y-4">
                  {attackChain.map((step, index) => (
                    <div
                      key={step.id}
                      className="relative border-l-4 border-red-500 pl-5"
                    >
                      <div className="flex items-center justify-between">
                        <h4 className="font-semibold">
                          {index + 1}. {step.title}
                        </h4>

                        <span className="rounded bg-red-100 px-2 py-1 text-xs">
                          {step.severity}
                        </span>
                      </div>

                      <div className="mt-1 text-sm text-gray-500">
                        Stage: {step.stage}
                      </div>

                      <p className="mt-2 text-sm">
                        {step.description}
                      </p>

                      {index < attackChain.length - 1 && (
                        <div className="mt-3 ml-2 text-red-500 text-xl">
                          ↓
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
            {/* Requirements */}
            <div
              className="rounded-2xl p-5 shadow-sm ring-1 ring-black/5 sm:p-6"
              style={{ backgroundColor: "var(--tint-blue)" }}
            >
              <h3 className="mb-3 text-base font-semibold text-[#2C5282]">
                Security Requirements Generated
              </h3>
              {reqs.length === 0 ? (
                <p className="text-sm text-[#4A5568]">No requirements generated.</p>
              ) : (
                <ul className="grid gap-2">
                  {reqs.map((r) => (
                    <li
                      key={r.id}
                      className="flex items-start gap-3 rounded-lg bg-white/70 p-3 ring-1 ring-black/5"
                    >
                      <span className="mt-0.5 shrink-0 rounded bg-[#2C5282] px-2 py-0.5 font-mono text-xs text-white">
                        {r.id}
                      </span>
                      <span className="text-sm text-[#2D3748]">{r.text}</span>
                    </li>
                  ))}
                </ul>
              )}
            </div>
            {/* Semgrep Validation
           
            <div className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5 sm:p-6">
              <h3 className="mb-3 text-base font-semibold text-[#2D3748]">
                Semgrep Static Analysis
              </h3>
              {semgrepFindings.length === 0 ? (
              <p className="text-sm text-gray-500">
              No Semgrep findings for the generated implementation.
              </p>
              ) : (
                <ul className="grid gap-3">
                {semgrepFindings.map((s, idx) => (
                  <li
                    key={idx}
                    className="rounded-lg border border-gray-200 p-3"
                  >
                    <div className="flex items-center gap-2">
                      <span className="rounded bg-red-600 px-2 py-1 text-xs text-white">
                        {s.severity}
                      </span>

                      <span className="font-mono text-xs">
                        {s.rule}
                      </span>
                    </div>

                    <p className="mt-2 text-sm">
                      {s.message}
                    </p>

                    <p className="mt-1 text-xs text-gray-500">
                      {s.path}:{s.line}
                    </p>
                  </li>
                ))}
              </ul>
              )}
            </div> */}
            {/* Semgrep Static Code Validation */}

            <div className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5 sm:p-6">
              <h3 className="mb-4 text-base font-semibold text-[#2D3748]">
                Semgrep Static Code Validation
              </h3>

              {semgrepFindings.length === 0 ? (
                <p className="text-sm text-gray-500">
                  No security issues were detected in the generated implementation.
                </p>
              ) : (
                <div className="space-y-4">
                  {semgrepFindings.map((finding, idx) => (
                    <div
                      key={idx}
                      className="rounded-xl border border-gray-200 p-4"
                    >
                      {/* Header */}
                      <div className="flex items-center justify-between">
                        <h4 className="text-lg font-semibold text-[#2D3748]">
                          {finding.title}
                        </h4>

                        <span
                          className={`rounded-full px-3 py-1 text-xs font-semibold text-white ${
                            finding.severity === "High"
                              ? "bg-red-600"
                              : finding.severity === "Medium"
                              ? "bg-yellow-500"
                              : "bg-blue-500"
                          }`}
                        >
                          {finding.severity}
                        </span>
                      </div>

                      {/* Occurrences */}
                      <p className="mt-2 text-sm text-gray-600">
                        <strong>Occurrences detected:</strong> {finding.occurrences}
                      </p>

                      {/* Explanation */}
                      <div className="mt-4">
                        <p className="text-sm font-semibold text-[#2D3748]">
                          What Semgrep detected
                        </p>

                        <p className="mt-1 text-sm text-gray-700">
                          {finding.description}
                        </p>
                      </div>

                      {/* Recommendation */}
                      <div className="mt-4 rounded-lg bg-green-50 p-3">
                        <p className="text-sm font-semibold text-green-800">
                          Recommendation
                        </p>

                        <p className="mt-1 text-sm text-green-700">
                          {finding.recommendation}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
        </section>
        )}
        
        {/* History */}
        <section className="mt-8 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5 sm:p-6">
          <div className="mb-3 grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3">
            <div className="flex min-w-0 items-center gap-2">
              <History className="h-5 w-5 shrink-0 text-[#2D3748]" />
              <h3 className="truncate text-base font-semibold text-[#2D3748]">
                Analysis History
              </h3>
            </div>
            {history.length > 0 && (
              <button
                onClick={clearHistory}
                className="shrink-0 rounded-md border border-gray-200 px-2 py-1 text-xs text-[#4A5568] hover:bg-gray-50"
              >
                Clear
              </button>
            )}
          </div>
          {history.length === 0 ? (
            <p className="text-sm text-[#718096]">
              No analyses yet. Run your first analysis above.
            </p>
          ) : (
            <ul className="grid gap-2">
              {history.map((h) => {
                const high = safeArray(h.result.consensus_threats);
                const low = safeArray(h.result.unique_threats);
                const total = high.length + low.length;
                return (
                  <li key={h.id}>
                    <button
                      onClick={() => loadHistory(h)}
                      className="grid w-full grid-cols-[minmax(0,1fr)_auto] items-center gap-3 rounded-lg border border-gray-100 bg-[#F7FAFC] p-3 text-left transition hover:border-[#4299E1]/40 hover:bg-white"
                    >
                      <div className="min-w-0">
                        <p className="truncate text-sm font-medium text-[#2D3748]">
                          {h.story.slice(0, 50)}
                          {h.story.length > 50 ? "…" : ""}
                        </p>
                        <p className="mt-0.5 text-xs text-[#718096]">
                          {new Date(h.timestamp).toLocaleString()}
                        </p>
                      </div>
                      <div className="flex shrink-0 gap-1 text-xs">
                        <span className="rounded-md bg-[#2D3748] px-2 py-1 text-white">
                          {total} total
                        </span>
                        <span className="rounded-md bg-[#48BB78] px-2 py-1 text-white">
                          {high.length} HIGH
                        </span>
                        <span className="rounded-md bg-[#ED8936] px-2 py-1 text-white">
                          {low.length} LOW
                        </span>
                      </div>
                    </button>
                  </li>
                );
              })}
            </ul>
          )}
        </section>

        <footer className="mt-10 pb-8 text-center text-xs text-[#718096]">
          TAMAC Framework · Demonstration UI for multi-agent STRIDE consensus
        </footer>
      </main>
    </div>
  );
}

// ============================================================
// STAT CARD COMPONENT
// ============================================================

function StatCard({
  label,
  value,
  accent,
}: {
  label: string;
  value: number;
  accent: string;
}) {
  return (
    <div className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5">
      <p className="text-xs font-medium uppercase tracking-wide text-[#718096]">
        {label}
      </p>
      <div className="mt-2 flex items-end gap-2">
        <span className="text-3xl font-bold" style={{ color: accent }}>
          {value}
        </span>
      </div>
      <div className="mt-3 h-1 w-full rounded-full" style={{ backgroundColor: accent, opacity: 0.2 }}>
        <div className="h-full rounded-full" style={{ backgroundColor: accent, width: "40%" }} />
      </div>
    </div>
  );
}

// ============================================================
// THREAT ROW COMPONENT
// ============================================================

function ThreatRow({ threat }: { threat: Threat }) {
  return (
    <li className="rounded-xl bg-white/80 p-4 ring-1 ring-black/5">
      <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3 sm:flex sm:items-center sm:justify-between">
        <div className="flex min-w-0 flex-wrap items-center gap-2">
          <span
            className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-semibold ${severityStyle(
              threat.severity,
            )}`}
          >
            {threat.severity}
          </span>
          <span className="shrink-0 rounded-md bg-[#2D3748] px-2 py-0.5 text-xs font-medium text-white">
            {threat.category}
          </span>
        </div>
        <span
          className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-medium ${sourceStyle(
            threat.source,
          )}`}
        >
          {threat.source}
        </span>
      </div>
      <p className="mt-2 text-sm text-[#2D3748]">{threat.description}</p>
      {threat.reasoning && (
        <p className="mt-1 text-xs text-[#718096]">
          <strong>Reasoning:</strong> {threat.reasoning}
        </p>
      )}
    </li>
  );
}