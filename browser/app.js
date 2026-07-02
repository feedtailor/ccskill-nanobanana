/* ccskill-nanobanana Gallery
 *
 * 静的リソースのみで動作するブラウズアプリ。
 * ローカル HTTP サーバ経由で index.json を fetch して一覧表示する。
 * 表示状態(選択画像・モデルフィルタ)は localStorage に保存して復帰する。
 */

"use strict";

const STORAGE_KEY = "ccskill-nanobanana-gallery-state";

const state = {
  entries: [],   // 新しい順
  filtered: [],
  filter: "all",
  current: -1,   // filtered 内の index
};

// ---------- utilities ----------

function $(id) {
  return document.getElementById(id);
}

function modelClass(alias) {
  if (alias === "lite" || alias === "pro") return alias;
  return "other";
}

function modelLabel(entry) {
  const alias = entry.model_alias || entry.model || "?";
  return alias === entry.model ? alias : `${alias}`;
}

function formatTimestamp(ts) {
  if (!ts) return "-";
  return ts.replace("T", " ");
}

function buildCommand(entry) {
  const parts = ["ccskill-nanobanana", "generate", quoteArg(entry.prompt || "")];
  if (entry.model_alias) parts.push("--model", entry.model_alias);
  if (entry.resolution) parts.push("--resolution", entry.resolution);
  if (entry.aspect_ratio) parts.push("--aspect", quoteArg(entry.aspect_ratio));
  for (const ref of entry.reference_images || []) {
    parts.push("--reference", quoteArg(ref));
  }
  return parts.join(" ");
}

function quoteArg(value) {
  // シェルのシングルクォートで安全に囲む
  return "'" + String(value).replace(/'/g, "'\\''") + "'";
}

function saveState() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({
      filter: state.filter,
      currentFile: state.current >= 0 ? state.filtered[state.current]?.file : null,
      scrollY: window.scrollY,
    }));
  } catch (_) { /* localStorage が使えない環境では状態保存しない */ }
}

function loadState() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || {};
  } catch (_) {
    return {};
  }
}

let toastTimer = null;
function showToast(message) {
  const toast = $("toast");
  toast.textContent = message;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 1800);
}

async function copyText(text, doneMessage) {
  try {
    await navigator.clipboard.writeText(text);
    showToast(doneMessage);
  } catch (_) {
    // clipboard API が使えない場合のフォールバック
    const ta = document.createElement("textarea");
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    ta.remove();
    showToast(doneMessage);
  }
}

// ---------- rendering ----------

function applyFilter() {
  state.filtered = state.filter === "all"
    ? state.entries
    : state.entries.filter((e) => (e.model_alias || e.model) === state.filter);
}

function renderFilters() {
  const nav = $("model-filters");
  const aliases = [...new Set(state.entries.map((e) => e.model_alias || e.model))];
  const options = ["all", ...aliases];
  nav.innerHTML = "";
  for (const opt of options) {
    const btn = document.createElement("button");
    btn.className = "filter-chip" + (state.filter === opt ? " active" : "");
    btn.textContent = opt === "all" ? "すべて" : opt;
    btn.addEventListener("click", () => {
      state.filter = opt;
      applyFilter();
      renderFilters();
      renderGrid();
      saveState();
    });
    nav.appendChild(btn);
  }
}

function renderGrid() {
  const grid = $("grid");
  grid.innerHTML = "";
  $("empty").hidden = state.filtered.length > 0;
  $("entry-count").textContent = `${state.filtered.length} 枚`;

  state.filtered.forEach((entry, i) => {
    const card = document.createElement("article");
    card.className = "card";
    card.tabIndex = 0;
    card.setAttribute("role", "button");

    const img = document.createElement("img");
    img.loading = "lazy";
    img.src = entry.file;
    img.alt = entry.prompt || "";
    card.appendChild(img);

    const overlay = document.createElement("div");
    overlay.className = "card-overlay";

    const prompt = document.createElement("p");
    prompt.className = "card-prompt";
    prompt.textContent = entry.prompt || "";
    overlay.appendChild(prompt);

    const meta = document.createElement("div");
    meta.className = "card-meta";
    const badge = document.createElement("span");
    const alias = entry.model_alias || entry.model || "?";
    badge.className = `model-badge ${modelClass(alias)}`;
    badge.textContent = alias;
    meta.appendChild(badge);
    const time = document.createElement("span");
    time.textContent = formatTimestamp(entry.timestamp);
    meta.appendChild(time);
    overlay.appendChild(meta);

    card.appendChild(overlay);

    const open = () => openViewer(i);
    card.addEventListener("click", open);
    card.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        open();
      }
    });

    grid.appendChild(card);
  });
}

// ---------- viewer ----------

function openViewer(index) {
  if (index < 0 || index >= state.filtered.length) return;
  state.current = index;
  const entry = state.filtered[index];

  $("viewer-image").src = entry.file;
  $("viewer-image").alt = entry.prompt || "";
  $("detail-prompt").textContent = entry.prompt || "";
  $("detail-command").textContent = buildCommand(entry);

  const alias = entry.model_alias || entry.model || "?";
  const badge = $("detail-model-badge");
  badge.className = `model-badge ${modelClass(alias)}`;
  badge.textContent = alias === entry.model ? alias : `${alias} · ${entry.model}`;

  renderMetaList(entry);

  const dl = $("btn-download");
  dl.href = entry.file;
  dl.setAttribute("download", entry.file.split("/").pop());

  $("position-indicator").textContent = `${index + 1} / ${state.filtered.length}`;
  $("viewer").hidden = false;
  document.body.style.overflow = "hidden";
  saveState();
}

function renderMetaList(entry) {
  const dl = $("detail-meta");
  dl.innerHTML = "";

  const rows = [
    ["モデル", entry.model || "-"],
    ["解像度", entry.resolution || "-"],
    ["アスペクト比", entry.aspect_ratio || "-"],
    ["生成日時", formatTimestamp(entry.timestamp)],
    ["形式", entry.mime_type || "-"],
    ["ファイル", entry.file ? entry.file.split("/").pop() : "-"],
  ];
  if (entry.project_dir) rows.push(["プロジェクト", entry.project_dir]);
  if ((entry.reference_images || []).length > 0) {
    rows.push(["参照画像", entry.reference_images.join("\n")]);
  }

  for (const [label, value] of rows) {
    const dt = document.createElement("dt");
    dt.textContent = label;
    const dd = document.createElement("dd");
    const span = document.createElement("span");
    span.textContent = value;
    dd.appendChild(span);

    // 値のコピーボタン(サイドバーの随所にコピー手段を用意)
    const btn = document.createElement("button");
    btn.className = "copy-btn";
    btn.textContent = "⧉";
    btn.title = `${label}をコピー`;
    btn.addEventListener("click", () => copyText(value, `${label}をコピーしました`));
    dd.appendChild(btn);

    dl.appendChild(dt);
    dl.appendChild(dd);
  }
}

function closeViewer() {
  $("viewer").hidden = true;
  document.body.style.overflow = "";
  state.current = -1;
  saveState();
}

function step(delta) {
  if (state.current < 0) return;
  const next = state.current + delta;
  if (next < 0 || next >= state.filtered.length) return;
  openViewer(next);
}

// ---------- bootstrap ----------

function wireEvents() {
  $("btn-close").addEventListener("click", closeViewer);
  $("btn-prev").addEventListener("click", () => step(-1));
  $("btn-next").addEventListener("click", () => step(1));

  $("copy-prompt").addEventListener("click", () => {
    const entry = state.filtered[state.current];
    if (entry) copyText(entry.prompt || "", "プロンプトをコピーしました");
  });
  $("copy-command").addEventListener("click", () => {
    const entry = state.filtered[state.current];
    if (entry) copyText(buildCommand(entry), "コマンドをコピーしました");
  });

  document.addEventListener("keydown", (ev) => {
    if ($("viewer").hidden) return;
    switch (ev.key) {
      case "ArrowLeft":
        ev.preventDefault();
        step(-1);
        break;
      case "ArrowRight":
        ev.preventDefault();
        step(1);
        break;
      case "Escape":
        closeViewer();
        break;
    }
  });

  // ビューア背景クリックで閉じる(画像・サイドバー上は除く)
  $("viewer").addEventListener("click", (ev) => {
    if (ev.target === $("viewer") || ev.target.classList.contains("viewer-stage")) {
      closeViewer();
    }
  });

  window.addEventListener("scroll", () => {
    // スクロール位置の保存は軽く間引く
    clearTimeout(window.__scrollSaveTimer);
    window.__scrollSaveTimer = setTimeout(saveState, 200);
  });
}

async function main() {
  wireEvents();

  let index = { entries: [] };
  try {
    const res = await fetch("index.json", { cache: "no-store" });
    if (res.ok) index = await res.json();
  } catch (err) {
    console.error("index.json の取得に失敗しました", err);
  }

  // 新しい順に表示
  state.entries = (index.entries || []).slice().reverse();

  const saved = loadState();
  if (saved.filter) state.filter = saved.filter;

  applyFilter();
  if (state.filter !== "all" && state.filtered.length === 0) {
    // 保存されたフィルタに該当が無ければ解除
    state.filter = "all";
    applyFilter();
  }

  renderFilters();
  renderGrid();

  // 表示状態の復帰
  if (saved.currentFile) {
    const idx = state.filtered.findIndex((e) => e.file === saved.currentFile);
    if (idx >= 0) openViewer(idx);
  }
  if (typeof saved.scrollY === "number" && state.current < 0) {
    window.scrollTo(0, saved.scrollY);
  }
}

main();
