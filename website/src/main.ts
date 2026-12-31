import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface SeedRow {
  seed: number;
  ratio_opt: number;
  ratio_unif: number;
  delta: number;
  mech_opt_dw: number;
  mech_unif_dw: number;
  opt_excess_within_eps: boolean;
  f_disagree: number;
}

const PREFS_KEY = "be-intentional-ledger";
const EXPORT_CLAIMS = ["C1", "C2", "C3", "C5", "C6", "C8"];
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const f3 = (x: number) => x.toFixed(3);
const signed = (x: number) => (x >= 0 ? "+" : "") + x.toFixed(3);

let wired = false;

function validRows(data: StudyData): SeedRow[] {
  const rows = data.seeds as SeedRow[] | undefined;
  if (!Array.isArray(rows) || rows.length === 0) throw new Error("no seed rows");
  for (const r of rows) {
    if (![r.seed, r.ratio_opt, r.ratio_unif, r.delta, r.mech_opt_dw, r.mech_unif_dw, r.f_disagree].every(Number.isFinite)) throw new Error("bad seed row");
  }
  return rows;
}

function drawChart(rows: SeedRow[], selected: number, compare: number): void {
  const svg = $<SVGSVGElement & HTMLElement>("#chart");
  const rowH = 28, top = 32, left = 64, right = 24, width = 720;
  const lo = 0.8, hi = 2.2;
  const x = (v: number) => left + ((Math.min(Math.max(v, lo), hi) - lo) / (hi - lo)) * (width - left - right);
  const height = top + rows.length * rowH + 16;
  svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
  svg.setAttribute("width", String(width));
  svg.setAttribute("height", String(height));
  const desc = svg.querySelector("desc")!.outerHTML;
  const parts: string[] = [desc];
  for (let t = lo; t <= hi + 1e-9; t += 0.2) {
    const tx = x(t);
    parts.push(`<line class="grid" x1="${tx}" x2="${tx}" y1="${top - 8}" y2="${height - 12}"/>`);
    parts.push(`<text class="tick" x="${tx}" y="${top - 14}" text-anchor="middle">${t.toFixed(1)}</text>`);
  }
  parts.push(`<line class="unity" x1="${x(1)}" x2="${x(1)}" y1="${top - 8}" y2="${height - 12}"/>`);
  rows.forEach((r, i) => {
    const y = top + i * rowH + rowH / 2;
    const cls = r.seed === selected ? "row sel" : r.seed === compare ? "row cmp" : "row";
    parts.push(`<g class="${cls}">`);
    parts.push(`<line class="rule" x1="${left}" x2="${width - right}" y1="${y}" y2="${y}"/>`);
    parts.push(`<text class="seed-label" x="${left - 12}" y="${y + 4}" text-anchor="end">seed ${r.seed}</text>`);
    parts.push(`<line class="link" x1="${x(r.ratio_unif)}" x2="${x(r.ratio_opt)}" y1="${y}" y2="${y}"/>`);
    parts.push(`<circle class="unif" cx="${x(r.ratio_unif)}" cy="${y}" r="5"/>`);
    parts.push(`<rect class="opt" x="${x(r.ratio_opt) - 2}" y="${y - 8}" width="4" height="16"/>`);
    parts.push(`</g>`);
  });
  svg.innerHTML = parts.join("");
}

function card(el: HTMLElement, r: SeedRow, title: string): void {
  el.innerHTML = `<h3>${title}: seed ${r.seed}</h3>
  <dl class="pair-list">
    <dt>Fairest model cost ratio</dt><dd class="fig accent-ink">${f3(r.ratio_opt)}</dd>
    <dt>Uniform samples cost ratio</dt><dd class="fig">${f3(r.ratio_unif)}</dd>
    <dt>Difference</dt><dd class="fig">${signed(r.delta)}</dd>
    <dt>Weight change of flipped items, fairest model</dt><dd class="fig">${signed(r.mech_opt_dw)}</dd>
    <dt>Weight change of flipped items, uniform samples</dt><dd class="fig">${signed(r.mech_unif_dw)}</dd>
    <dt>Excess loss within epsilon</dt><dd>${r.opt_excess_within_eps ? "yes" : "no, over budget"}</dd>
    <dt>Bayes-optimal predictions changed by the split</dt><dd class="fig">${r.f_disagree} of 1,000</dd>
  </dl>`;
}

function render(data: StudyData): void {
  const rows = validRows(data);
  const seeds = rows.map((r) => r.seed);
  const prefs = readPrefs(PREFS_KEY, { seed: seeds[0], compare: seeds[seeds.length - 1] });
  if (!seeds.includes(prefs.seed)) prefs.seed = seeds[0];
  if (!seeds.includes(prefs.compare)) prefs.compare = seeds[seeds.length - 1];
  const seedSel = $<HTMLSelectElement>("#seed");
  const cmpSel = $<HTMLSelectElement>("#compare");
  const opts = seeds.map((s) => `<option value="${s}">Seed ${s}</option>`).join("");
  seedSel.innerHTML = opts;
  cmpSel.innerHTML = opts;
  const byId = new Map(rows.map((r) => [r.seed, r]));
  const first = rows[0];
  $("#example").innerHTML = `<p class="example-line">Saved example, seed ${first.seed}: fairest model ratio <span class="fig">${f3(first.ratio_opt)}</span>, uniform samples <span class="fig">${f3(first.ratio_unif)}</span>, ${first.opt_excess_within_eps ? "within" : "over"} budget.</p>`;

  const update = () => {
    const a = byId.get(prefs.seed)!;
    const b = byId.get(prefs.compare)!;
    seedSel.value = String(a.seed);
    cmpSel.value = String(b.seed);
    card($("#card-a"), a, "Inspected");
    card($("#card-b"), b, "Compared");
    const diff = a.delta - b.delta;
    $("#compare-line").textContent = a.seed === b.seed
      ? "Both selections are the same seed."
      : `Seed ${a.seed}'s difference is ${Math.abs(diff).toFixed(3)} ${diff >= 0 ? "higher" : "lower"} than seed ${b.seed}'s.`;
    drawChart(rows, a.seed, b.seed);
    writePrefs(PREFS_KEY, prefs);
  };

  const playState = $("#playstate");
  const playBtn = $<HTMLButtonElement>("#play");
  const playback = new Playback(seeds.length, 600, (i) => { prefs.seed = seeds[i]; update(); }, (s) => { playState.textContent = s; });
  playBtn.hidden = reducedMotion.matches;
  $<HTMLButtonElement>("#pause").hidden = reducedMotion.matches;

  if (!wired) {
    wired = true;
    seedSel.addEventListener("change", () => { prefs.seed = Number(seedSel.value); update(); });
    cmpSel.addEventListener("change", () => { prefs.compare = Number(cmpSel.value); update(); });
    playBtn.addEventListener("click", () => { if (playState.textContent === "done") playback.jump(0); playback.play(); });
    $("#pause").addEventListener("click", () => playback.pause());
    $("#export").addEventListener("click", () => {
      const a = byId.get(prefs.seed)!;
      const b = byId.get(prefs.compare)!;
      downloadJson(`be-intentional-seed-${a.seed}-vs-${b.seed}.json`, { inspected: a, compared: b, difference_of_deltas: a.delta - b.delta }, data, EXPORT_CLAIMS);
    });
  }
  update();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
