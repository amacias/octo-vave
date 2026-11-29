// fwcards.js: the firmware cards, octopus validation badges, trait icons and the
// "Also popular" list, shared by the app's Firmware tab and the GitHub Pages homepage.
// The homepage loads a copy (docs/js/fwcards.js) kept identical by tools/fm1_site.py.
//
// Everything renders from the /api/firmware payload, or its published snapshot
// docs/data/firmware.json. Library actions (download into the library, import, reveal,
// log installed) need the local server: the app passes them in as `app` hooks, and
// without hooks a card links straight to the release files instead.

// ================================================================ helpers

export function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === "class") e.className = v;
    else if (k === "text") e.textContent = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (["value", "checked", "disabled", "selected"].includes(k)) e[k] = v;
    else e.setAttribute(k, v === true ? "" : v);
  }
  for (const c of kids.flat(Infinity)) if (c != null && c !== false) e.append(c instanceof Node ? c : String(c));
  return e;
}

export const fmtBytes = (n) => (n > 1048576 ? `${(n / 1048576).toFixed(1)} MB` : `${Math.round(n / 1024)} KB`);
export const normVer = (v) => String(v || "").trim().replace(/^v/i, "").toLowerCase();

/**
 * "Also popular": the ranked projects after the cards (from #from+1 to #30), one line each.
 * The app shows it as a card; with `bare` the caller (the homepage) gets { head, list } to place itself.
 */
export function fwDirectory(fw, { from = 10, bare = false } = {}) {
  const dir = (fw.ranked || []).slice(from);
  if (!dir.length) return null;
  const range = `#${dir[0].rank}–#${dir[dir.length - 1].rank}`;
  if (!bare) {
    const list = fwDirList(fw, dir);
    return h("section", { class: "card dir" },
      h("div", { class: "section-head" }, h("h3", { text: "Also popular" }),
        h("a", { class: "muted", href: fw.discovery?.source || "https://github.com/cicloid/awesome-fm-1", target: "_blank", rel: "noopener", text: "full list ↗" })),
      list);
  }
  const full = h("a", { class: "muted", href: fw.discovery?.source || "https://github.com/cicloid/awesome-fm-1", target: "_blank", rel: "noopener", text: "full list ↗" });
  return { range, full, list: fwDirList(fw, dir) };
}

function fwDirList(fw, dir) {
  return h("ol", { class: "dir-list" }, dir.map((p) => {
      const f = fw.catalog.find((c) => c.id === p.id);
      const val = f && validationState(fw, f);
      const lat = p.latest ? `\nLatest ${shortVer(p.latest.version)} · ${p.latest.date}` : "";
      return h("li", { title: `${p.name}: ${p.desc}${p.license ? ` (${p.license})` : ""}${lat}${p.live ? "" : "\nNumbers from the offline snapshot"}` },
        h("span", { class: "dir-rank", text: `#${p.rank}` }),
        h("span", { class: "dir-main" },
          h("a", { href: p.url, target: "_blank", rel: "noopener", text: p.name }),
          val && octoFor(val.v, valTitle(val), val.current),
          p.desc && h("span", { class: "dir-desc", text: " · " + p.desc })),
        h("span", { class: "dir-stats", text: `★ ${fmtNum(p.stars)}  ⬇ ${fmtNum(p.downloads)}` }));
    }));
}

/** The "Validated" card (app and homepage): the rows of validatedList(fw, actions). */
export function validatedSection(fw, actions, { empty = "Nothing validated yet." } = {}) {
  const rows = validatedList(fw, actions);
  return h("section", { class: "card val" },
    h("div", { class: "section-head" }, h("h3", { text: "Validated" })),
    rows.length ? h("div", { class: "val-list" }, rows) : h("p", { class: "muted", text: empty }));
}

/**
 * The record a firmware's validated line shows: Stock's baseline, else its newest passing
 * validation (what Install Stable puts on the FM-1), else its newest failed one. With
 * `current` false when a newer stable release hasn't been tested.
 */
export function shownValidation(fw, f) {
  if (f.id === BASELINE.id) {
    const v = (fw.validated || []).find((r) => isBaseline(r) && outcome(r) !== "failed");
    if (v) return { v, current: true };
  }
  return installableState(fw, f) || validationState(fw, f);
}

/**
 * "Validated": one line per listed firmware with a validation, in columns: octopus, name and
 * version, test date, tagline, then on the right a newer untested version, Install Latest and
 * Install Stable (`actions(f, v)` returns [stable, latest]). The details (steps, checks, notes,
 * stock) are in the line's tooltip.
 */
export function validatedList(fw, actions = () => null) {
  return fw.catalog.filter(isListed)
    .map((f) => ({ f, st: shownValidation(fw, f) }))
    .filter(({ st }) => st)
    .sort((a, b) => a.f.name.localeCompare(b.f.name))
    .map(({ f, st }) => {
      const v = st.v;
      const tip = validationTip(v) + (st.current ? "" : `\nNewer release ${shortVer(st.newer.version)} hasn't been tested yet.`);
      const [stable, latest] = [].concat(actions(f, v) || []);
      return h("div", { class: "val-row " + outcome(v), title: tip, "data-id": f.id },
        octoFor(v, tip, st.current),
        h("span", { class: "val-name" }, h("b", { text: f.name }), " ", h("span", { class: "mono", text: shortVer(v.version) })),
        h("span", { class: "val-date muted", text: v.date }),
        h("span", { class: "val-desc muted", text: f.tagline || "" }),
        h("span", { class: "val-new" }, !st.current && st.newer && [h("span", { class: "ver-new", text: "new" }), " ", h("span", { class: "mono", text: shortVer(st.newer.version) })]),
        h("span", { class: "val-act" }, latest),
        h("span", { class: "val-act" }, stable));
    });
}

// ---------------------------------------------------------------- firmware art

const ICON = {
  dl: "M12 3v12m0 0l-5-5m5 5l5-5M4 19h16",
  ext: "M14 4h6v6m0-6L10 14M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5",
  play: "M7 4l13 8-13 8z",
  code: "M8 7l-5 5 5 5M16 7l5 5-5 5",
  doc: "M6 3h9l4 4v14H6zM14 3v5h5M9 13h7M9 17h7",
  check: "M5 12l5 5 9-10",
  flash: "M12 3v9m0 0l-4-4m4 4l4-4M5 15h14v5H5z",
};
export function icon(k) {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", "ic");
  const p = document.createElementNS("http://www.w3.org/2000/svg", "path");
  p.setAttribute("d", ICON[k]); s.append(p);
  return s;
}

// ---------------------------------------------------------------- validation

/** The stock firmware every validation is tested against, and the identity its package installs:
 *  the reversion image the Install button routes through (fm1flash.js) and a line of its own in
 *  the validated list. V16 since the V16 rebase (V15 before; V16 → V15 garbles presets). */
export const BASELINE = { id: "official", version: "V16", identity: "FM-1_016" };
/** The stock every record without "stock" was tested on: all records before the V16 rebase. */
export const LEGACY_STOCK = "V15";
export const isBaseline = (v) => v?.id === BASELINE.id && verKey(v.version) === verKey(BASELINE.version);
/**
 * Stock versions that don't go back to the baseline cleanly: catalog.json's stock traits.oneWay,
 * { from: "V16", note }. From V16 on, stock keeps its data in a format V15 misreads.
 */
export const oneWayFor = (catalog) => (catalog || []).find((c) => c.id === BASELINE.id)?.traits?.oneWay || null;
export const isOneWay = (ow, id, version) => !!ow && id === BASELINE.id && !!version && newerFirst({ version }, { version: ow.from }) <= 0;

/** "Stock" + "V16" → "Stock V16"; "ChoralRoot" + "v0.32" → "ChoralRoot v0.32". */
export function nameVer(name, version) {
  const v = shortVer(String(version || "").trim());
  if (!v || name.toLowerCase().endsWith(v.toLowerCase())) return name;
  if (/^V\d+$/i.test(v) && /\sV\d+$/i.test(name)) return name.replace(/V\d+$/i, v.toUpperCase());
  return `${name} ${v}`;
}
// firmware/validated.json is written by hands-on validation sessions (see
// VALIDATION.md). The octopus colour is the outcome: orange = validated cleanly
// (installed, ran, reverted to stock), purple = validated with issues, red = failed.
// Grey = untested: a newer stable release hasn't been tested yet. Partial records show nothing.

const OCTO = '<svg viewBox="0 0 32 32" class="octo" aria-hidden="true">'
  + '<path style="fill:var(--octo,#F07A2B)" d="M16 3C10 3 6 7.3 6 13c0 3.2 1.4 5.6 3.4 7.1L7 24.5c-.6 1.1-1.9 1.5-3 1-.6-.3-1.3.1-1.2.8.2 1.6 2 2.6 3.7 2.1 1.6-.5 2.6-1.8 3.4-3.2l1.6-2.8.5 4.2c.1 1.2-.6 2.3-1.7 2.7-.6.2-.6 1.1.1 1.2 2 .4 3.8-1 4-3l.4-4.3h2.4l.4 4.3c.2 2 2 3.4 4 3 .7-.1.7-1 .1-1.2-1.1-.4-1.8-1.5-1.7-2.7l.5-4.2 1.6 2.8c.8 1.4 1.8 2.7 3.4 3.2 1.7.5 3.5-.5 3.7-2.1.1-.7-.6-1.1-1.2-.8-1.1.5-2.4.1-3-1l-2.4-4.4C24.6 18.6 26 16.2 26 13c0-5.7-4-10-10-10z"/>'
  + '<circle cx="12.4" cy="13" r="2" fill="#fff"/><circle cx="19.6" cy="13" r="2" fill="#fff"/>'
  + '<circle cx="12.8" cy="13.4" r="1" fill="#2b1a10"/><circle cx="20" cy="13.4" r="1" fill="#2b1a10"/></svg>';

// Card traits: source (egg cracked open / closed), checksum published (green check). Grey = no / unknown.
// catalog.json still records traits.revert, requires_stock_version and install_method (checked by
// fm1_validate.py); the cards stopped showing them in #18.
const TRAIT_SVG = {
  open: '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="shell" d="M5 13.2l2.3 2 2.3-2.4 2.4 2.4 2.4-2.4 2.3 2.4 2.3-2C19 18.4 16 22 12 22s-7-3.6-7-8.8z"/>'
    + '<circle class="yolk" cx="12" cy="14.6" r="2.3"/>'
    + '<path class="shell" transform="rotate(-16 12 9) translate(0 -2)" d="M5.4 10.2C6.2 5.4 8.8 2 12 2s5.8 3.4 6.6 8.2l-2.2-1.6-2.3 2.3-2.1-2.3-2.2 2.3-2.2-2.3z"/></svg>',
  closed: '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="shell" d="M12 2C8.2 2 5 8 5 13.4 5 18.4 8 22 12 22s7-3.6 7-8.6C19 8 15.8 2 12 2z"/></svg>',
  sum: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle class="bg" cx="12" cy="12" r="10"/><path class="fg" d="M7.2 12.4l3.2 3.2 6.4-6.8" fill="none" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
};

function trait(kind, cls, title) {
  const s = h("span", { class: `trait ${kind} ${cls}`, title });
  s.innerHTML = TRAIT_SVG[kind === "egg" ? cls : kind];
  return s;
}

/** The trait icons for a card. latest/primary: its newest release and main file (may be absent). */
function fwTraits(f, latest, primary) {
  const t = f.traits || {};
  // uncurated cards come from GitHub repos that had to carry a license to rank
  const open = t.source ? t.source === "open" : f.source?.type === "github";
  const sum = !latest ? null : !!(latest.sha256sums || latest.sha256files?.[primary?.name] || primary?.sha256);
  const note = (s) => (s ? "\n" + s : "");
  return h("span", { class: "fw-traits" },
    trait("egg", open ? "open" : "closed", (open ? "Open source" : "Closed source") + note(t.sourceNote)),
    trait("sum", sum ? "on" : "off",
      sum === true ? `Checksum published: downloads of ${shortVer(latest.version)} are checked against the project's SHA256`
        : sum === false ? (latest.assets?.length ? `No checksum published for ${shortVer(latest.version)}: downloads can't be verified`
          : "No checksum: there is no separate firmware file to check")
          : "Checksum unknown until Check for updates"));
}

// ---------------------------------------------------------------- stock baseline (#19)
// A validation record's "stock": the stock version the test installed from and reverted to.
// Left out = V15 (LEGACY_STOCK: every record before the V16 rebase). During the rebase every
// record shows a small seal with its stock, on its card and its All Validated Firmware line:
// blue V16 = rebased, pink V15 = not rebased yet. Stock's own records get none (its V16 record
// was tested from V15). Temporary: once every firmware has a V16 record the seals can go.
export const stockOf = (v) => v?.stock || LEGACY_STOCK;
/** Tested on stock newer than V15. */
export const offBaseline = (v) => verKey(stockOf(v)) !== verKey(LEGACY_STOCK);
/** Tested on the current baseline: what a test needs to count under the V16 routing. */
export const onBaseline = (v) => verKey(stockOf(v)) === verKey(BASELINE.version);
/** A pass on older stock whose version failed on the baseline (FM-1+VA 102 on V16): every Install
 *  now goes through the baseline, so it isn't offered. */
export const failsOnBaseline = (fw, v) => v.id !== BASELINE.id && !onBaseline(v)
  && (fw.validated || []).some((r) => r.id === v.id && verKey(r.version) === verKey(v.version) && onBaseline(r) && outcome(r) === "failed");
const stockTip = (v) => {
  const s = stockOf(v).toUpperCase();
  return onBaseline(v) || offBaseline(v) ? `Tested against stock ${s}: installed from ${s} and reverted to ${s}`
    : `Tested against stock ${s}: not rebased on stock ${BASELINE.version} yet`;
};
const STOCK_SVG = (s) => '<svg viewBox="0 0 24 24" aria-hidden="true"><circle class="bg" cx="12" cy="12" r="10.5"/>'
  + `<circle class="ring" cx="12" cy="12" r="8.6"/><text class="fg-text" x="12" y="14.9" text-anchor="middle">${s.replace(/[^A-Za-z0-9.]/g, "")}</text></svg>`;
/** The stock seal for a firmware's record (blue V16, pink V15), none for stock itself. */
export function stockSeal(v, title = stockTip(v)) {
  if (!v || v.id === BASELINE.id) return null;
  const s = h("span", { class: "trait stock on" + (offBaseline(v) ? "" : " legacy"), title });
  s.innerHTML = STOCK_SVG(stockOf(v).toUpperCase());
  return s;
}

/** The octopus colours, then a stock seal per stock the firmware records were tested on. */
export function octoLegend(fw = null) {
  const recs = (fw?.validated || []).filter((v) => isValidated(v) && v.id !== BASELINE.id);
  const now = recs.find(offBaseline), old = recs.find((v) => !offBaseline(v));
  return h("span", { class: "val-legend muted" },
    octo("Validated", "clean"), "validated", octo("Validated with issues", "issues"), "with issues", octo("Failed validation", "failed"), "failed",
    octo("Untested: a newer release hasn't been tested yet", "clean older"), "untested",
    now && [stockSeal(now), `tested on stock ${stockOf(now).toUpperCase()}`],
    old && [stockSeal(old), `stock ${LEGACY_STOCK}, not rebased yet`]);
}

export function traitLegend() {
  return h("span", { class: "trait-legend muted" },
    trait("egg", "open", "Open source"), "open", trait("egg", "closed", "Closed source"), "closed source",
    trait("sum", "on", "Checksum published"), "checksum",
    h("span", { class: "trait-off-note", text: "(grey = no or unknown)" }));
}

export function octo(title, cls = "") {
  const s = h("span", { class: "octo-wrap " + cls, title });
  s.innerHTML = OCTO;
  return s;
}

const allSteps = (v) => !!(v?.steps?.install && v?.steps?.run && v?.steps?.revert);
/** clean | issues | failed, or null for a partial record (not shown). */
export function outcome(v) {
  if (["clean", "issues", "failed"].includes(v?.result)) return v.result;
  return allSteps(v) ? "clean" : null;
}
export const isValidated = (v) => outcome(v) !== null;
export const OUTCOME_LABEL = { clean: "Validated", issues: "Validated with issues", failed: "Failed validation" };
export const octoFor = (v, title, current = true) => octo(title, `${outcome(v)}${current ? "" : " older"}`);

/** Records with an outcome for a firmware id, newest first. */
function validationsFor(fw, id) {
  return (fw.validated || []).filter((v) => v.id === id && isValidated(v))
    .sort((a, b) => String(b.date).localeCompare(String(a.date)));
}

/** Newer first: by test date, then by version number ("v2.8.5" before "v2.8.1"). */
export function newerFirst(a, b) {
  const nums = (v) => (verKey(v).match(/\d+/g) || []).map(Number);
  const x = nums(a.version), y = nums(b.version);
  for (let i = 0; i < Math.max(x.length, y.length); i++) if ((y[i] || 0) !== (x[i] || 0)) return (y[i] || 0) - (x[i] || 0);
  return 0;
}

/**
 * The validated-firmware list: once a newer version of a firmware has been tested, the older
 * records drop out of the list (they stay in validated.json as history). If the newest test
 * failed, the newest passing record stays too, so its Install button is still there. The baseline stock
 * (BASELINE) always keeps its line: it's what every other firmware goes back to.
 */
export function latestValidations(fw) {
  const byId = new Map();
  for (const v of (fw.validated || []).filter(isValidated)) (byId.get(v.id) || byId.set(v.id, []).get(v.id)).push(v);
  return [...byId.values()].flatMap((vals) => {
    vals.sort((a, b) => String(b.date).localeCompare(String(a.date)) || newerFirst(a, b));
    const keep = [vals[0]];
    const pass = vals.find((v) => outcome(v) !== "failed");
    if (pass && pass !== vals[0]) keep.push(pass);
    const base = vals.find((v) => isBaseline(v) && outcome(v) !== "failed");
    if (base && !keep.includes(base)) keep.push(base);
    return keep;
  });
}


/**
 * Comparable version: "ghoulbox-v2.3.2", "v2.3.2" and "2.3.2" are the same release,
 * "1.6" equals "1.6.0", "V15" → "15"; suffixes like "-rc1" stay significant.
 */
export function verKey(v) {
  const s = String(v || "").trim().toLowerCase();
  const m = s.match(/(\d+(?:\.\d+)+)(.*)$/);
  if (!m) return normVer(shortVer(s));
  return m[1].replace(/(\.0+)+$/, "") + m[2].replace(/[\s()[\]]/g, "");
}

/**
 * Octopus state for a card: the best validated record and whether it is current.
 * A newer *stable* release greys it out until revalidated; pre-releases never do.
 * Without release info (offline, not checked) a validation shows as current.
 */
export function validationState(fw, f) {
  const vals = validationsFor(fw, f.id);
  if (!vals.length) return null;
  const rels = fw.releases?.sources?.[f.id]?.releases || [];
  let best = null, idx = -1;
  for (const v of vals) {
    const i = rels.findIndex((r) => verKey(r.version) === verKey(v.version));
    if (i >= 0 && (idx < 0 || i < idx)) { best = v; idx = i; }
  }
  // No live release info: fall back on the nightly watcher's verdict in validated.json.
  if (!rels.length) return { v: vals[0], current: !vals[0].supersededBy, newer: vals[0].supersededBy && { version: vals[0].supersededBy } };
  // releases are newest first; anything listed before the validated one is newer. A list that
  // doesn't have the validated version (older than the test) counts only higher version numbers.
  const newer = (idx >= 0 ? rels.slice(0, idx) : rels.filter((r) => newerFirst(r, vals[0]) < 0)).find((r) => !r.prerelease);
  return { v: best || vals[0], current: !newer, newer };
}

/** validationState over the passing records only (clean or with issues): what Install puts on the FM-1. */
export function installableState(fw, f) {
  return validationState({ ...fw, validated: (fw.validated || []).filter((v) => ["clean", "issues"].includes(outcome(v))) }, f);
}

export function valTitle(st) {
  return validationTip(st.v) + (st.current ? "" : `\nNewer release ${shortVer(st.newer.version)} hasn't been tested yet.`);
}

export function stepsText(v) {
  const m = (k, label) => `${label} ${v.steps?.[k] ? "✓" : "✗"}`;
  return [m("install", "installed"), m("run", "ran"), m("revert", "reverted")].join(" · ");
}

export function validationTip(v) {
  return `${OUTCOME_LABEL[outcome(v)]}: ${v.version} on ${v.date}. ${stepsText(v)}${v.checks ? `\nChecks: ${v.checks}` : ""}`
    + (v.id !== BASELINE.id ? `\n${stockTip(v)}.` : "")
    + (v.notes ? `\n${v.notes}` : "") + (v.method === "manual" ? `\n${MANUAL_TIP(v)}` : "");
}
/** Records made with the app's Validate button ("method": "manual"); "local" = not in validated.json yet. */
const MANUAL_TIP = (v) => "Manual validation: tested by hand and recorded with Validate in the app"
  + (v.local ? ". Only on this computer (data/validated-local.json) until a pull request adds it to the repository." : ".");

// Each firmware is shown by a real screen capture from its own repo or docs
// (stored in web/img/fw/, source linked in catalog art.credit).
function fwArt(f) {
  const wrap = h("div", { class: "fw-art" });
  if (f.art?.image) {
    wrap.append(h("img", { src: f.art.image, alt: `${f.name} screen`, title: f.art.credit ? "Screen from " + f.art.credit : "" }));
  } else {
    // neutral stand-in screen: no screenshot is ever downloaded automatically
    wrap.classList.add("ph");
    wrap.append(h("span", { text: f.name.replace(/[^A-Za-z0-9]+/g, " ").trim().slice(0, 10).toUpperCase() || "FM-1" }));
  }
  return wrap;
}

// ---------------------------------------------------------------- cards

/** "ghoulbox-v2.3.2" → "v2.3.2", "fumi-1.0.7" → "1.0.7" */
export const shortVer = (v) => String(v).replace(/^[A-Za-z][A-Za-z0-9]*-(?=v?\d)/, "");
export const fmtNum = (n) => (n == null ? "–" : n >= 1000 ? (n / 1000).toFixed(n >= 10000 ? 0 : 1) + "k" : String(n));
export function relTime(d) {
  const days = Math.floor((Date.now() - Date.parse(d)) / 864e5);
  return isNaN(days) ? d : days <= 0 ? "today" : days === 1 ? "1 d ago" : days < 45 ? `${days} d ago` : d.slice(0, 10);
}

/**
 * One firmware card. Face: screen, name, octopus, tagline, the two actions and the tags.
 * More: icons, author and homepage, GitHub stats, description, then the repository facts and
 * every release on one line (lined up across the row; a release's tag copies its SHA256).
 * `app` holds the page's actions: { stable(f) → Install Stable (the validated version) or null,
 * latest(f) → Install Latest (the newest release no passing validation covers) or null, toast(msg, err) }.
 */
export function fwCard(f, fw, rank, app = null) {
  const src = fw.releases?.sources?.[f.id];
  const st = src?.stats;
  const isCurrent = fw.installed?.id === f.id;
  const rels = src?.releases || [];
  const latest = rels.find((r) => !r.prerelease) || rels[0];
  const primary = latest?.assets.find((a) => /\.fwsc$/i.test(a.name)) || latest?.assets[0];
  const L = f.links || {};
  const val = validationState(fw, f);
  const valBadge = val && octoFor(val.v, valTitle(val), val.current);
  const iconLink = (url, ic, title) => url && h("a", { class: "mini", href: url, target: "_blank", rel: "noopener", title }, icon(ic));
  const home = L.install || L.docs || L.repo;

  // every release, one line: version, date, validated (green) / failed (red) / untested (grey).
  // The tag copies the release's SHA256: the tested file's for a validated one, else the published one.
  const recs = (fw.validated || []).filter((v) => v.id === f.id && isValidated(v));
  const relTag = (rel) => {
    const mine = recs.filter((v) => verKey(v.version) === verKey(rel.version));
    const pass = mine.find((v) => outcome(v) !== "failed");
    const o = pass ? "validated" : mine.length ? "failed" : "untested";
    const sha = pass?.sha256 || mine[0]?.sha256 || releaseSha(fw, f, rel);
    if (!sha) return h("span", { class: "rel-tag " + o, text: o, title: "No SHA256 published for this release" });
    const tag = h("a", { href: "#", class: "rel-tag " + o, text: o, title: `Click to copy the SHA256\n${sha}` });
    tag.onclick = (e) => { e.preventDefault(); copySha({ sha256: sha, version: `${f.name} ${shortVer(rel.version)}` }, tag, app?.toast); };
    return tag;
  };
  const relLine = (rel) => h("div", { class: "rel-line" },
    h("span", { class: "mono", text: shortVer(rel.version) }), h("span", { class: "muted", text: rel.date || "" }), relTag(rel));

  const more = h("details", { class: "fw-more" }, h("summary", { text: "More" }),
    h("div", { class: "fw-more-top" },
      h("div", { class: "fw-icons" },
        (L.docs || L.repo) && h("span", { class: "fw-tools" }, iconLink(L.docs, "doc", "Manual / docs"), iconLink(L.repo, "code", "Source code")),
        fwTraits(f, latest, primary),
        val && stockSeal(val.v)),
      h("div", { class: "by" }, h("span", { class: "by-name", text: f.author }),
        home && h("a", { href: home, target: "_blank", rel: "noopener", text: "homepage ↗" }),
        f.curated === false && h("span", { class: "fw-uncur", title: "Built from GitHub metadata: no curated catalog entry (screen, tagline) yet", text: "not curated yet" })),
      (st || src?.error) && h("div", { class: "fw-stats" },
        st && h("span", { title: "GitHub stars" }, "★ ", fmtNum(st.stars)),
        st?.downloads > 0 && h("span", { title: "Firmware downloads, all releases" }, "⬇ ", fmtNum(st.downloads)),
        src?.error && !st && h("span", { class: "badge bad", title: src.error, text: "check failed" }),
        src?.stale && st && h("span", { class: "fw-partial", title: src.stale, text: "cached" })),
      f.summary && h("p", { text: f.summary })),
    // from here on the cards of a row line up (alignRow)
    h("div", { class: "fw-more-facts" },
      st && h("p", { class: "muted", text: `${st.license || "no license"} · ${st.releases} releases · updated ${st.pushed}` }),
      rels.length > 0 && h("div", { class: "rel-list" }, rels.map(relLine))));
  more.addEventListener("toggle", () => syncRow(more));

  const title = [f.name, f.tagline].filter(Boolean).join(": ");
  return h("div", { class: "fw-card" + (isCurrent ? " current" : ""), "data-id": f.id, style: `--h:${f.art?.hue ?? 20}` },
    h("div", { class: "fw-head", title },
      fwArt(f),
      h("div", { class: "fw-headtext" },
        h("div", { class: "fw-title" }, h("b", { text: f.name }),
          h("span", { class: "grow" }), rank && h("span", { class: "rank", text: `#${rank}` })),
        h("div", { class: "fw-tag", text: f.tagline || "" }))),
    h("div", { class: "fw-actions" }, valBadge, app?.stable?.(f), app?.latest?.(f)),
    // always there (even empty): the card's four parts sit on the row's shared tracks, so More lines up
    h("div", { class: "fw-chips" }, (f.tags || []).slice(0, 3).map((t) => h("span", { text: t }))),
    more);
}

/** The published SHA256 of a release's FM-1 file, or of the same file in the app's library. */
function releaseSha(fw, f, rel) {
  const a = (rel.assets || []).find((x) => /\.fwsc$/i.test(x.name) && !/[-_.](smk-?\d+|mke|elite)(?=[-_.])/i.test(x.name));
  if (!a) return null;
  const lib = (fw.library?.[f.id] || []).find((l) => verKey(l.version) === verKey(rel.version) && l.name === a.name);
  return rel.sha256files?.[a.name] || a.sha256 || lib?.sha256 || null;
}

/** Opening or closing "More" on a card does the same for the other cards in its grid row. */
function syncRow(more) {
  const card = more.closest(".fw-card");
  if (!card?.parentElement) return;
  const row = [...card.parentElement.children].filter((c) => c.offsetTop === card.offsetTop);
  for (const c of row) {
    const d = c !== card && c.querySelector("details.fw-more");
    if (d && d.open !== more.open) d.open = more.open;
  }
  requestAnimationFrame(() => alignRow(row));
}

/** Open More in a row: start every card's facts and release list at the same height. */
function alignRow(row) {
  const facts = row.map((c) => c.querySelector("details.fw-more[open] .fw-more-facts")).filter(Boolean);
  facts.forEach((el) => { el.style.marginTop = ""; });
  if (facts.length < 2) return;
  const tops = facts.map((el) => el.getBoundingClientRect().top);
  const max = Math.max(...tops);
  facts.forEach((el, i) => { el.style.marginTop = `${max - tops[i]}px`; });
}

// a resized window reflows the rows: line the open ones up again
if (typeof window !== "undefined") {
  let t = 0;
  window.addEventListener("resize", () => {
    clearTimeout(t);
    t = setTimeout(() => {
      const rows = new Map();
      for (const c of document.querySelectorAll(".fw-card")) {
        if (!c.querySelector("details.fw-more[open]")) continue;
        const key = `${c.parentElement && [...document.querySelectorAll(".fw-cards")].indexOf(c.parentElement)}:${c.offsetTop}`;
        (rows.get(key) || rows.set(key, []).get(key)).push(c);
      }
      for (const row of rows.values()) alignRow(row);
    }, 150);
  });
}

/** Copy a validated file's full sha256; `toast` reports the result (the homepage flashes the button instead). */
export function copySha(v, btn, toast) {
  const say = (msg, err) => {
    if (toast) return toast(msg, err);
    const was = btn.textContent;
    btn.textContent = err ? "Select it" : "Copied";
    setTimeout(() => { btn.textContent = was; }, 1500);
  };
  navigator.clipboard.writeText(v.sha256)
    .then(() => say(`SHA256 of ${v.file || v.version} copied`), () => say("Couldn't copy: select it from the tooltip", true));
}

/** No file Octo-Vave can flash: no release lists a .fwsc (FM-1 Open's Workbench page). */
export function webOnly(fw, f) {
  const rels = fw.releases?.sources?.[f.id]?.releases;
  return !!f.links?.install && !!rels?.length && !rels.some((r) => (r.assets || []).some((a) => /\.fwsc$/i.test(a.name)));
}
/** Install Stable for webOnly firmware: the project's own installer page. */
export function webInstall(f) {
  return h("a", { class: "btn fw-inst", href: f.links.install, target: "_blank", rel: "noopener",
    title: `${f.name} installs from its own page` }, icon("flash"), "Install Stable ↗");
}

/** The originals: M-VAVE's own firmware, plus catalog entries marked "original" (FM-1+VA, the
 *  first custom firmware). */
export const isOriginal = (f) => !!f && (f.kind !== "community" || f.original === true);
/** Firmware the pages show: the originals and open source. Closed-source community firmware isn't listed. */
export const isListed = (f) => !!f && (isOriginal(f) || f.traits?.source !== "closed");

/**
 * The card sections of the Firmware page: Originals, then the top 10 (server-ranked open source,
 * by ln(1+stars) + ln(1+downloads)). `boxed` (the homepage) puts each group in a card box.
 * Returns { nodes, carded } so the caller can list files without a card.
 */
export function fwSections(fw, app = null, { boxed = false } = {}) {
  const byId = new Map(fw.catalog.map((f) => [f.id, f]));
  const originals = fw.catalog.filter(isOriginal);
  const top = (fw.ranked || []).filter((p) => byId.has(p.id) && isListed(byId.get(p.id)) && !isOriginal(byId.get(p.id))).slice(0, 10);
  const carded = new Set(originals.map((f) => f.id).concat(top.map((p) => p.id)));
  const group = (title, cards) => boxed
    ? h("section", { class: "card fw-group" }, h("div", { class: "section-head" }, h("h3", { text: title })), h("div", { class: "fw-cards" }, cards))
    : [h("h2", { class: "fw-section", text: title }), h("div", { class: "fw-cards" }, cards)];
  const nodes = [
    group("Originals", originals.map((f) => fwCard(f, fw, null, app))),
    group("Top 10", top.map((p) => fwCard(byId.get(p.id), fw, p.rank, app))),
  ];
  return { nodes: nodes.flat(), carded };
}
