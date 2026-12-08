const token = location.hash.slice(1);
const view = document.getElementById("view");
let symptomText = "";

// Build elements with textContent only, so typed or system text is never run as HTML.
function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value);
  }
  node.append(...children.flat().filter((c) => c !== null && c !== ""));
  return node;
}

async function api(name, data = {}) {
  const response = await fetch("/api/" + name, {
    method: "POST", headers: { "X-Token": token }, body: JSON.stringify(data),
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error);
  return result;
}

// Run a request and show the outcome (or the error) inside `target`.
async function load(target, button, name, data, draw) {
  if (button) button.disabled = true;
  target.replaceChildren(el("p", { class: "mute" }, "Working..."));
  try {
    target.replaceChildren(...[draw(await api(name, data))].flat());
  } catch (error) {
    target.replaceChildren(el("p", { class: "error" }, error.message));
  }
  if (button) button.disabled = false;
}

const area = () => el("div", { class: "grid", style: "grid-template-columns:1fr" });
const button = (label, onclick, primary) =>
  el("button", { class: primary ? "btn primary" : "btn", onclick }, label);
const header = (title, sub) => el("header", {}, el("h1", {}, title), el("p", { class: "sub" }, sub));
const list = (tag, items) => el(tag, {}, items.map((i) => el("li", {}, i)));
const badge = (status, label) => el("span", { class: "badge " + status.toLowerCase() }, label || status);

const guides = {
  network: { page: "Network", title: "Network troubleshooter", icon: "📶", blurb: "Wi-Fi, websites, DNS",
    words: /wi-?fi|internet|network|web|dns|online|connect/i,
    sub: "Tests your connection by contacting 1.1.1.1 or 8.8.8.8 and looking up a well-known website." },
  slow: { page: "Slow PC", title: "Slow PC troubleshooter", icon: "🐢", blurb: "Lag, freezing, startup",
    words: /slow|lag|freez|hang|sluggish|startup/i,
    sub: "Looks at processor, memory, free space, uptime and the names of your biggest programs." },
  storage: { page: "Storage", title: "Storage troubleshooter", icon: "💾", blurb: "Full drive, large folders",
    words: /storage|space|full|disk|drive|save/i,
    sub: "Measures free space and folder sizes. It does not open or delete your files." },
};

function dashboard() {
  const out = el("div", { class: "bento" });
  const tiles = Object.values(guides).map((g) => el("button", { class: "card tile", onclick: () => show(g.page) },
    el("span", { class: "icon" }, g.icon), el("b", {}, g.page), el("span", { class: "mute" }, g.blurb)));
  const draw = ({ metrics: m, analysis }) => {
    const ring = (title, percent, detail) => {
      const colour = percent >= 95 ? "var(--fail)" : percent >= 85 ? "var(--warn)" : "var(--accent)";
      return el("div", { class: "card center" }, el("h2", {}, title),
        el("div", { class: "ring", style: `--p:${percent};--c:${colour}` }, Math.round(percent) + "%"),
        el("p", { class: "mute" }, detail));
    };
    const health = el("div", { class: "card hero" },
      el("p", { class: "mute" }, "PC status"),
      el("h2", { class: "big " + analysis.status.toLowerCase() },
        analysis.findings.length ? "Needs attention" : "Looking good"),
      analysis.findings.length
        ? analysis.findings.map((f) => el("div", { class: "check" }, badge(f.severity),
            el("div", {}, el("b", {}, f.title), el("div", { class: "mute" }, f.message))))
        : el("p", {}, "No usage warnings. This is not a full hardware health test."),
      el("p", { class: "mute" }, `${m.operating_system} ${m.operating_version}`),
      el("div", { class: "row" }, button("What's wrong? (Ctrl+K)", openPalette, true)));
    return [health,
      ring("Processor", m.cpu_usage, `${m.cpu_cores} logical cores`),
      ring("Memory", m.ram_usage, `${m.available_ram} GB available`),
      ring("System drive", m.disk_usage, `${m.free_disk} GB free`),
      ...tiles];
  };
  const refresh = button("Refresh", () => load(out, refresh, "system", {}, draw));
  load(out, refresh, "system", {}, draw);
  return [el("div", { class: "row spread" },
    header("Your PC at a glance", "Check it, then fix it."), refresh), out];
}

function troubleshooter(id) {
  const guide = guides[id];
  const out = area();
  const input = el("textarea", { placeholder: "What is going wrong? This goes into the report.",
    "aria-label": "Describe the problem" });
  input.value = symptomText;
  symptomText = "";
  let outcome = null;

  const draw = ({ checks, step }) => {
    const checkCard = el("div", { class: "card" }, checks.map((c, i) =>
      el("div", { class: "check appear", style: `animation-delay:${i * 120}ms` },
        badge(c.status, { fail: "Attention" }[c.status]),
        el("div", {}, el("b", {}, c.title), el("div", { class: "mute" }, c.detail)))));
    if (step.type === "question") {
      const choices = [["yes", "Yes"], ["no", "No"], ["unsure", "Not sure"]].map(([value, label]) =>
        button(label, () => load(out, null, "guide_answer", { key: step.key, value }, draw)));
      return [checkCard, el("div", { class: "card result" }, el("h2", {}, step.text),
        el("div", { class: "row" }, choices))];
    }
    const message = el("div");
    const record = (value, text) => { outcome = value; message.replaceChildren(el("p", {}, text)); };
    return [checkCard, el("div", { class: "card result" },
      el("h2", {}, step.cause), list("ol", step.steps),
      step.repair ? repairButton() : null,
      el("div", { class: "row" }, "Did this fix it?",
        button("Yes", () => record("yes", "Good, it is fixed.")),
        button("No", () => record("no", "Save the report and give it to a technician.")),
        button("Save technician report", () => load(message, null, "guide_report",
          { symptom: input.value, outcome }, (r) => el("p", {}, "Report saved: " + r.path)), true)),
      message)];
  };
  const start = button("Run checks", () => {
    outcome = null;
    load(out, start, "guide_start", { guide: id }, draw);
  }, true);
  return [header(guide.title, guide.sub), input, el("div", { class: "row" }, start), out];
}

// A repair always needs a second click to confirm.
function repairButton() {
  const box = el("div");
  const ask = () => box.replaceChildren(
    el("p", { class: "mute" }, "Runs 'ipconfig /flushdns' (Windows only). No files are changed."),
    el("div", { class: "row" },
      button("Confirm repair", () => load(box, null, "repair", { id: "flush_dns", confirmed: true },
        (r) => el("p", { class: r.success ? "pass" : "error" }, r.output)), true),
      button("Cancel", reset)));
  const reset = () => box.replaceChildren(button("Clear DNS cache", ask));
  reset();
  return box;
}

function drivers() {
  const out = area();
  const scan = button("Scan for driver problems", () => load(out, scan, "drivers", {}, ({ devices }) =>
    devices.length
      ? devices.map((d) => el("div", { class: "card" }, el("h2", {}, d.name),
          el("p", {}, `${d.meaning} (Windows code ${d.code})`), el("p", { class: "mute" }, d.advice)))
      : el("p", { class: "normal" }, "Windows reports no device problems.")), true);
  return [header("Driver health", "Devices that Windows reports as having a problem."),
    el("div", { class: "row" }, scan), out];
}

function assistant() {
  const out = area();
  const input = el("textarea", { placeholder: "Example: websites do not load although Wi-Fi is connected",
    "aria-label": "Describe the problem" });
  input.value = symptomText;
  symptomText = "";
  const draw = (r) => {
    const note = el("div");
    return el("div", { class: "card result" },
      el("h2", {}, "Best guess: " + r.category),
      el("p", { class: "mute" }, `Model score ${Math.round(r.confidence * 100)}%. ` +
        "This small demonstration model is often wrong, so check the guess."),
      el("b", {}, "Possible causes"), list("ul", r.possible_causes),
      el("b", {}, "Next steps"), list("ol", r.recommendations),
      el("div", { class: "row" },
        r.category === "Network" ? button("Troubleshoot this network problem", () => {
          symptomText = r.symptom;
          show("Network");
        }, true) : null,
        button("Export report", () => load(note, null, "export", {},
          (x) => el("p", {}, "Saved: " + x.path)))),
      note);
  };
  const go = button("Analyse", () => load(out, go, "diagnose", { symptom: input.value }, draw), true);
  return [header("Symptom assistant", "Describe one problem at a time."), input,
    el("div", { class: "row" }, go), out];
}

function history() {
  const out = area();
  load(out, null, "history", {}, ({ records }) => records.length
    ? records.map((r) => el("div", { class: "card" }, el("b", {}, r.category),
        el("p", {}, r.symptom), el("p", { class: "mute" }, new Date(r.created_at).toLocaleString())))
    : el("p", { class: "mute" }, "No diagnoses yet. Try the Assistant."));
  return [header("History", "Your ten most recent assistant diagnoses."), out];
}

const pages = { Dashboard: dashboard, Network: () => troubleshooter("network"),
  "Slow PC": () => troubleshooter("slow"), Storage: () => troubleshooter("storage"),
  Drivers: drivers, Assistant: assistant, History: history };

function show(name) {
  document.getElementById("nav").replaceChildren(...Object.keys(pages).map((page) => {
    const item = el("button", { onclick: () => show(page) }, page);
    if (page === name) item.setAttribute("aria-current", "page");
    return item;
  }));
  view.replaceChildren(...pages[name]());
}

// Command bar: keyword match to a troubleshooter. No model involved.
const palette = document.getElementById("palette");
const query = document.getElementById("query");
const results = document.getElementById("results");

function matches() {
  const text = query.value.trim();
  const found = Object.values(guides).filter((g) => !text || g.words.test(text));
  const items = found.map((g) => ({ label: `${g.icon} ${g.title}`, page: g.page }));
  if (!found.length) items.push({ label: "Ask the symptom assistant", page: "Assistant" });
  return items.map((i) => ({ ...i, text }));
}

function go(item) {
  palette.close();
  symptomText = item.text;
  show(item.page);
}

function openPalette() {
  if (palette.open) return;
  query.value = "";
  suggest();
  palette.showModal();
}

function suggest() {
  results.replaceChildren(...matches().map((item) => button(item.label, () => go(item))));
}

query.addEventListener("input", suggest);
query.addEventListener("keydown", (e) => { if (e.key === "Enter") go(matches()[0]); });
document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); openPalette(); }
});
document.getElementById("search").addEventListener("click", openPalette);

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  try { localStorage.setItem("theme", theme); } catch { /* storage blocked */ }
}
document.getElementById("theme").addEventListener("click", () =>
  setTheme(document.documentElement.dataset.theme === "light" ? "dark" : "light"));
try { setTheme(localStorage.getItem("theme") || "dark"); } catch { setTheme("dark"); }

show("Dashboard");
