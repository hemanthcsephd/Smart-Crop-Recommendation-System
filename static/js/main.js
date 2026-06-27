/* ═════════════════════════════════════════════════════════════
   Smart Crop Recommendation System — Main JS
   ═════════════════════════════════════════════════════════════ */

"use strict";

/* ─── Presets ──────────────────────────────────────────────────────────────── */
const PRESETS = {
  rice:   { N:90,  P:42,  K:43,  temperature:20.87, humidity:82.0, ph:6.50,  rainfall:202.93 },
  maize:  { N:69,  P:37,  K:42,  temperature:23.05, humidity:66.98, ph:5.80, rainfall:113.18 },
  banana: { N:120, P:15,  K:29,  temperature:22.14, humidity:89.85, ph:6.38, rainfall:270.84 },
  apple:  { N:14,  P:14,  K:36,  temperature:11.53, humidity:92.34, ph:5.47, rainfall:216.01 },
  coffee: { N:83,  P:45,  K:60,  temperature:25.61, humidity:71.52, ph:7.01, rainfall:226.65 },
};

/* ─── Utility helpers ──────────────────────────────────────────────────────── */
const el   = (id) => document.getElementById(id);
const fmt  = (v, d) => parseFloat(v).toFixed(d);

/* ─── Dark-mode toggle ─────────────────────────────────────────────────────── */
const htmlEl    = document.documentElement;
const themeIcon = el("themeIcon");
const themeBtn  = el("themeToggle");

function getStoredTheme() {
  return localStorage.getItem("theme") || "light";
}
function applyTheme(theme) {
  htmlEl.setAttribute("data-bs-theme", theme);
  themeIcon.className = theme === "dark"
    ? "bi bi-sun-fill"
    : "bi bi-moon-stars-fill";
  localStorage.setItem("theme", theme);
}

// Apply on load
applyTheme(getStoredTheme());

themeBtn.addEventListener("click", () => {
  const next = htmlEl.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
  applyTheme(next);
});

/* ─── Slider ↔ text-input sync ─────────────────────────────────────────────── */
const PARAMS = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"];

function updateSliderTrack(rangeEl) {
  const min  = parseFloat(rangeEl.min);
  const max  = parseFloat(rangeEl.max);
  const val  = parseFloat(rangeEl.value);
  const pct  = ((val - min) / (max - min)) * 100;
  rangeEl.style.setProperty("--pct", `${pct.toFixed(1)}%`);
}

PARAMS.forEach((param) => {
  const rangeEl = el(param);
  const textEl  = el(`${param}-text`);
  const valBadge = el(`${param}-val`);
  const dec = parseInt(rangeEl.dataset.decimals || "1", 10);

  const syncFromRange = () => {
    const v = fmt(rangeEl.value, dec);
    textEl.value    = v;
    valBadge.textContent = v;
    updateSliderTrack(rangeEl);
    if (param === "ph") updatePhIndicator(parseFloat(rangeEl.value));
  };

  const syncFromText = () => {
    let v = parseFloat(textEl.value);
    if (isNaN(v)) return;
    v = Math.min(Math.max(v, parseFloat(rangeEl.min)), parseFloat(rangeEl.max));
    rangeEl.value = v;
    valBadge.textContent = fmt(v, dec);
    updateSliderTrack(rangeEl);
    if (param === "ph") updatePhIndicator(v);
  };

  rangeEl.addEventListener("input", syncFromRange);
  textEl.addEventListener("input",  syncFromText);
  textEl.addEventListener("change", syncFromText);

  // Init track fill
  updateSliderTrack(rangeEl);
});

/* ─── pH indicator ─────────────────────────────────────────────────────────── */
function updatePhIndicator(ph) {
  const indicator = el("ph-indicator");
  if (!indicator) return;
  const pct = ((ph - 3.5) / (10 - 3.5)) * 100;
  indicator.style.left = `${pct.toFixed(1)}%`;
}
updatePhIndicator(6.5);

/* ─── Presets ──────────────────────────────────────────────────────────────── */
document.querySelectorAll(".preset-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const preset = PRESETS[btn.dataset.preset];
    if (!preset) return;

    PARAMS.forEach((param) => {
      const rangeEl  = el(param);
      const textEl   = el(`${param}-text`);
      const valBadge = el(`${param}-val`);
      const dec = parseInt(rangeEl.dataset.decimals || "1", 10);

      rangeEl.value = preset[param];
      textEl.value  = fmt(preset[param], dec);
      valBadge.textContent = fmt(preset[param], dec);
      updateSliderTrack(rangeEl);
    });

    updatePhIndicator(preset.ph);

    // Visual feedback
    btn.classList.add("active");
    setTimeout(() => btn.classList.remove("active"), 600);
  });
});

/* ─── Form submission & prediction ────────────────────────────────────────── */
const form      = el("cropForm");
const predictBtn = el("predictBtn");
const btnText   = el("btnText");
const btnSpinner = el("btnSpinner");
const placeholder = el("placeholder");
const resultsDiv  = el("results");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  setLoading(true);

  const payload = {};
  PARAMS.forEach((p) => { payload[p] = parseFloat(el(p).value); });

  try {
    const res  = await fetch("/predict", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify(payload),
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.error || "Server error");
    }

    const data = await res.json();
    renderResults(data);

  } catch (err) {
    showError(err.message);
  } finally {
    setLoading(false);
  }
});

function setLoading(on) {
  predictBtn.disabled = on;
  btnText.classList.toggle("d-none",  on);
  btnSpinner.classList.toggle("d-none", !on);
}

/* ─── Render results ───────────────────────────────────────────────────────── */
function renderResults(data) {
  const top = data.top3[0];

  // Show results, hide placeholder
  placeholder.classList.add("d-none");
  resultsDiv.classList.remove("d-none");

  // Animate card in
  el("topCard").classList.remove("result-animate");
  void el("topCard").offsetWidth; // reflow
  el("topCard").classList.add("result-animate");

  // Top crop
  el("topEmoji").textContent    = top.emoji;
  el("topCropName").textContent = capitalise(top.crop);
  el("topConfVal").textContent  = `${top.confidence}%`;
  el("cropTip").textContent     = data.tip;

  // Confidence bar (animate after short delay)
  const topBar = el("topConfBar");
  topBar.style.width = "0%";
  setTimeout(() => { topBar.style.width = `${top.confidence}%`; }, 80);

  // Pulse effect
  el("topCard").classList.remove("pulse-success");
  void el("topCard").offsetWidth;
  el("topCard").classList.add("pulse-success");

  // Top 3 list
  const listEl = el("top3List");
  listEl.innerHTML = "";
  data.top3.forEach((item, idx) => {
    const row = document.createElement("div");
    row.className = "alt-crop-row result-animate";
    row.style.animationDelay = `${idx * 0.08}s`;
    row.innerHTML = `
      <span class="alt-rank rank-${idx + 1}">${idx + 1}</span>
      <span style="font-size:1.3rem">${item.emoji}</span>
      <span class="fw-medium flex-grow-1">${capitalise(item.crop)}</span>
      <div class="alt-conf-bar-wrap">
        <div class="alt-conf-bar" style="width:0%" data-target="${item.confidence}"></div>
      </div>
      <span class="text-muted fw-medium" style="min-width:42px;text-align:right;font-size:.82rem">${item.confidence}%</span>
    `;
    listEl.appendChild(row);
  });

  // Animate alternative bars
  setTimeout(() => {
    document.querySelectorAll(".alt-conf-bar").forEach((bar) => {
      bar.style.width = `${bar.dataset.target}%`;
    });
  }, 120);

  // Feature importance
  const chartEl = el("featureChart");
  chartEl.innerHTML = "";
  const fi = data.features;
  const maxVal = Math.max(...Object.values(fi));

  Object.entries(fi)
    .sort((a, b) => b[1] - a[1])
    .forEach(([feat, score], idx) => {
      const pct = ((score / maxVal) * 100).toFixed(1);
      const row = document.createElement("div");
      row.className = "feat-row";
      row.innerHTML = `
        <span class="feat-name">${feat}</span>
        <div class="feat-bar-wrap">
          <div class="feat-bar" style="width:0%" data-target="${pct}"></div>
        </div>
        <span class="feat-pct">${(score * 100).toFixed(1)}%</span>
      `;
      chartEl.appendChild(row);
    });

  // Animate feature bars
  setTimeout(() => {
    document.querySelectorAll(".feat-bar").forEach((bar) => {
      bar.style.width = `${bar.dataset.target}%`;
    });
  }, 200);

  // Scroll to results on mobile
  if (window.innerWidth < 992) {
    setTimeout(() => {
      resultsDiv.scrollIntoView({ behavior: "smooth", block: "start" });
    }, 100);
  }
}

/* ─── Error toast ──────────────────────────────────────────────────────────── */
function showError(msg) {
  // Bootstrap toast
  const toastHtml = `
    <div class="toast align-items-center text-bg-danger border-0 position-fixed bottom-0 end-0 m-3"
         id="errorToast" role="alert" style="z-index:9999">
      <div class="d-flex">
        <div class="toast-body fw-medium">
          <i class="bi bi-exclamation-triangle-fill me-2"></i>${msg}
        </div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
      </div>
    </div>`;
  document.body.insertAdjacentHTML("beforeend", toastHtml);
  const toastEl  = document.getElementById("errorToast");
  const bsToast  = new bootstrap.Toast(toastEl, { delay: 4000 });
  bsToast.show();
  toastEl.addEventListener("hidden.bs.toast", () => toastEl.remove());
}

/* ─── Utility ──────────────────────────────────────────────────────────────── */
function capitalise(str) {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

/* ─── Navbar scroll effect ─────────────────────────────────────────────────── */
window.addEventListener("scroll", () => {
  const nav = el("mainNav");
  nav.classList.toggle("shadow", window.scrollY > 10);
});

/* ─── Intersection observer for how-cards ──────────────────────────────────── */
const observer = new IntersectionObserver(
  (entries) => entries.forEach((e) => {
    if (e.isIntersecting) {
      e.target.style.opacity = "1";
      e.target.style.transform = "translateY(0)";
    }
  }),
  { threshold: 0.15 }
);

document.querySelectorAll(".how-card").forEach((card, i) => {
  card.style.opacity    = "0";
  card.style.transform  = "translateY(24px)";
  card.style.transition = `opacity .5s ease ${i * 0.1}s, transform .5s ease ${i * 0.1}s`;
  observer.observe(card);
});
