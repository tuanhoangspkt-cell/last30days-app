const SOURCE_META = {
  x: { label: "X / Twitter", color: "#0ea5e9" },
  tiktok: { label: "TikTok", color: "#ec4899" },
  youtube: { label: "YouTube", color: "#ef4444" },
  reddit: { label: "Reddit", color: "#f97316" },
  instagram: { label: "Instagram", color: "#a855f7" },
  hackernews: { label: "Hacker News", color: "#eab308" },
  polymarket: { label: "Polymarket", color: "#10b981" },
  github: { label: "GitHub", color: "#64748b" },
  pinterest: { label: "Pinterest", color: "#e11d48" },
  threads: { label: "Threads", color: "#334155" },
  grounding: { label: "Web", color: "#4f46e5" },
};

const VIDEO_SOURCES = new Set(["tiktok", "youtube", "instagram"]);
const DISC_SOURCES = new Set(["x", "reddit", "hackernews", "threads", "polymarket", "github"]);

let currentMode = "single";
let currentDepth = "default";
let selectedSources = new Set(["all"]);
let currentJobId = null;
let currentJob = null;
let currentReport = null;
let activeFilter = "all";
let pollTimer = null;
let savedBookmarkUrls = new Set();
let allBookmarksCache = [];
let qaHistory = [];

const $ = (id) => document.getElementById(id);

const heroSection = $("heroSection");
const brandHomeBtn = $("brandHomeBtn");
const themeToggleBtn = $("themeToggleBtn");
const searchForm = $("searchForm");
const singleInputRow = $("singleInputRow");
const compareInputRow = $("compareInputRow");
const companyInputRow = $("companyInputRow");
const trendingInputRow = $("trendingInputRow");
const sourcePickerRow = $("sourcePickerRow");

const topicInput = $("topicInput");
const topicAInput = $("topicAInput");
const topicBInput = $("topicBInput");
const companyInput = $("companyInput");
const companyHiringCheck = $("companyHiringCheck");
const companyCompCheck = $("companyCompCheck");
const companyCompListInput = $("companyCompListInput");
const trendingDomainInput = $("trendingDomainInput");
const submitBtn = $("submitBtn");
const compareSubmitBtn = $("compareSubmitBtn");
const companySubmitBtn = $("companySubmitBtn");
const trendingSubmitBtn = $("trendingSubmitBtn");

const toggleAdvancedBtn = $("toggleAdvancedBtn");
const advancedOptionsRow = $("advancedOptionsRow");
const daysSelect = $("daysSelect");
const registerSelect = $("registerSelect");
const aiProviderSelect = $("aiProviderSelect");
const xHandleInput = $("xHandleInput");
const corpusDirInput = $("corpusDirInput");
const checkCorpusBtn = $("checkCorpusBtn");
const corpusStatus = $("corpusStatus");

const diffResultsContainer = $("diffResultsContainer");
const competitorsResultsContainer = $("competitorsResultsContainer");
const historyDiffBar = $("historyDiffBar");
const diffOldSelect = $("diffOldSelect");
const diffNewSelect = $("diffNewSelect");
const runDiffBtn = $("runDiffBtn");

const doctorOpenBtn = $("doctorOpenBtn");
const doctorModal = $("doctorModal");
const doctorBackdrop = $("doctorBackdrop");
const closeDoctorBtn = $("closeDoctorBtn");
const doctorProbeBtn = $("doctorProbeBtn");
const doctorSummaryBox = $("doctorSummaryBox");
const doctorSourcesList = $("doctorSourcesList");

const poolKeyNameSelect = $("poolKeyNameSelect");
const poolKeyValInput = $("poolKeyValInput");
const addPoolKeyBtn = $("addPoolKeyBtn");
const keyPoolList = $("keyPoolList");

const homeRecentBlock = $("homeRecentBlock");
const homeRecentList = $("homeRecentList");

const progressSection = $("progressSection");
const progressTitle = $("progressTitle");
const progressSub = $("progressSub");
const progressLogs = $("progressLogs");
const elapsedBadge = $("elapsedBadge");
const cancelJobBtn = $("cancelJobBtn");
const errorSection = $("errorSection");
const errorMessage = $("errorMessage");

const resultsSection = $("resultsSection");
const resultTopic = $("resultTopic");
const resultMeta = $("resultMeta");
const aiSummaryCard = $("aiSummaryCard");
const aiProviderBadge = $("aiProviderBadge");
const aiSummaryBody = $("aiSummaryBody");

const singleResultsContainer = $("singleResultsContainer");
const compareResultsContainer = $("compareResultsContainer");
const trendingResultsContainer = $("trendingResultsContainer");
const batchResultsContainer = $("batchResultsContainer");
const compareAiBox = $("compareAiBox");
const compareGrid = $("compareGrid");
const trendingList = $("trendingList");
const batchList = $("batchList");

const insightsBlock = $("insightsBlock");
const chartsBlock = $("chartsBlock");
const clustersBlock = $("clustersBlock");
const clustersList = $("clustersList");
const quotesBlock = $("quotesBlock");
const quotesList = $("quotesList");
const videosList = $("videosList");
const discussionsList = $("discussionsList");
const sourceFilters = $("sourceFilters");
const resultsList = $("resultsList");
const healthBadges = $("healthBadges");

const feedSearchInput = $("feedSearchInput");
const feedSortSelect = $("feedSortSelect");
const studioProvider = $("studioProvider");
const studioToneInput = $("studioToneInput");
const studioOutputWrap = $("studioOutputWrap");
const studioTextarea = $("studioTextarea");
const copyStudioBtn = $("copyStudioBtn");

const followupBox = $("followupBox");
const qaChipsRow = $("qaChipsRow");
const clearQaBtn = $("clearQaBtn");
const followupForm = $("followupForm");
const followupInput = $("followupInput");
const followupBtn = $("followupBtn");
const followupAnswers = $("followupAnswers");

const cntVideos = $("cntVideos");
const cntDisc = $("cntDisc");
const cntAll = $("cntAll");

const translateViBtn = $("translateViBtn");
const pinWatchlistBtn = $("pinWatchlistBtn");
const exportSlidesBtn = $("exportSlidesBtn");
const exportCsvBtn = $("exportCsvBtn");
const exportHtmlBtn = $("exportHtmlBtn");
const printPdfBtn = $("printPdfBtn");
const copySummaryBtn = $("copySummaryBtn");

const historyBtn = $("historyBtn");
const historyModal = $("historyModal");
const historyBackdrop = $("historyBackdrop");
const closeHistoryBtn = $("closeHistoryBtn");
const historyList = $("historyList");
const historyPreview = $("historyPreview");

const apiKeyBtn = $("apiKeyBtn");
const apiKeyBtnLabel = $("apiKeyBtnLabel");
const apiKeyModal = $("apiKeyModal");
const apiKeyBackdrop = $("apiKeyBackdrop");
const closeApiKeyBtn = $("closeApiKeyBtn");
const apiUsageBox = $("apiUsageBox");
const apiKeysList = $("apiKeysList");
const apiWarningBanner = $("apiWarningBanner");
const switchApiQuickBtn = $("switchApiQuickBtn");

const watchlistBtn = $("watchlistBtn");
const watchlistModal = $("watchlistModal");
const watchlistBackdrop = $("watchlistBackdrop");
const closeWatchlistBtn = $("closeWatchlistBtn");
const watchlistAddInput = $("watchlistAddInput");
const watchlistAddBtn = $("watchlistAddBtn");
const runAllWatchlistBtn = $("runAllWatchlistBtn");
const watchlistItems = $("watchlistItems");
const scheduleBar = $("scheduleBar");

const bookmarksBtn = $("bookmarksBtn");
const bmCountBadge = $("bmCountBadge");
const bookmarksModal = $("bookmarksModal");
const bookmarksBackdrop = $("bookmarksBackdrop");
const closeBookmarksBtn = $("closeBookmarksBtn");
const bookmarkSearchInput = $("bookmarkSearchInput");
const bookmarksList = $("bookmarksList");
const copyBookmarksBtn = $("copyBookmarksBtn");
const toastContainer = $("toastContainer");

function refreshIcons() {
  if (window.lucide && typeof window.lucide.createIcons === "function") {
    window.lucide.createIcons();
  }
}

function showToast(message, icon = "check") {
  const el = document.createElement("div");
  el.className = "toast";
  el.innerHTML = `<i data-lucide="${icon}"></i><span>${escapeHtml(message)}</span>`;
  toastContainer.appendChild(el);
  refreshIcons();
  setTimeout(() => {
    el.style.opacity = "0";
    el.style.transition = "opacity 0.2s";
    setTimeout(() => el.remove(), 220);
  }, 2400);
}

function renderMarkdownSafe(mdText) {
  const raw = String(mdText || "");
  if (window.marked && window.DOMPurify) {
    return window.DOMPurify.sanitize(window.marked.parse(raw, { breaks: true }));
  }
  return `<p style="white-space:pre-wrap">${escapeHtml(raw)}</p>`;
}

function applyTheme(theme) {
  const isDark = theme === "dark";
  document.body.classList.toggle("dark", isDark);
  themeToggleBtn.innerHTML = `<i data-lucide="${isDark ? "sun" : "moon"}"></i>`;
  localStorage.setItem("l30d_theme", theme);
  refreshIcons();
}

themeToggleBtn.addEventListener("click", () => {
  applyTheme(document.body.classList.contains("dark") ? "light" : "dark");
});

brandHomeBtn.addEventListener("click", () => {
  heroSection.classList.remove("compact");
  resultsSection.classList.add("hidden");
  errorSection.classList.add("hidden");
  loadHomeRecent();
  topicInput.focus();
});

// Keyboard shortcuts: Ctrl+K / '/' focuses search, Esc closes modals
document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
    e.preventDefault();
    switchMode("single");
    topicInput.focus();
    topicInput.select();
  } else if (e.key === "Escape") {
    [historyModal, apiKeyModal, watchlistModal, bookmarksModal, doctorModal].forEach((m) => m.classList.add("hidden"));
  }
});

function fmtNum(n) {
  if (!n) return "0";
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + "M";
  if (n >= 1_000) return (n / 1_000).toFixed(1) + "K";
  return String(n);
}

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function sourceInfo(src) {
  return SOURCE_META[src] || { label: src, color: "#4f46e5" };
}

function switchMode(mode) {
  currentMode = mode;
  document.querySelectorAll(".seg-tab").forEach((t) => t.classList.toggle("active", t.dataset.mode === mode));
  singleInputRow.classList.toggle("hidden", mode !== "single");
  compareInputRow.classList.toggle("hidden", mode !== "compare");
  companyInputRow.classList.toggle("hidden", mode !== "company");
  trendingInputRow.classList.toggle("hidden", mode !== "trending");
  sourcePickerRow.classList.toggle("hidden", mode === "trending" || mode === "company");
}
document.querySelectorAll(".seg-tab").forEach((tab) => tab.addEventListener("click", () => switchMode(tab.dataset.mode)));

companyCompCheck.addEventListener("change", () => {
  companyCompListInput.classList.toggle("hidden", !companyCompCheck.checked);
});

toggleAdvancedBtn.addEventListener("click", () => {
  const isHidden = advancedOptionsRow.classList.toggle("hidden");
  toggleAdvancedBtn.classList.toggle("active", !isHidden);
});

checkCorpusBtn.addEventListener("click", async () => {
  const path = corpusDirInput.value.trim();
  if (!path) {
    corpusStatus.textContent = "Chưa nhập đường dẫn";
    return;
  }
  corpusStatus.textContent = "Đang kiểm tra...";
  try {
    const r = await fetch("/api/check-dir", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path }),
    });
    const d = await r.json();
    if (d.valid) {
      corpusStatus.style.color = "var(--emerald)";
      corpusStatus.textContent = `✓ Tìm thấy ${d.files} file (.md/.txt/.pdf)`;
    } else {
      corpusStatus.style.color = "var(--rose)";
      corpusStatus.textContent = d.error || "Thư mục không hợp lệ";
    }
  } catch (err) {
    corpusStatus.textContent = err.message;
  }
});

function switchResultTab(tabName) {
  document.querySelectorAll(".rtab").forEach((t) => t.classList.toggle("active", t.dataset.rtab === tabName));
  $("tabOverview").classList.toggle("hidden", tabName !== "overview");
  $("tabVideos").classList.toggle("hidden", tabName !== "videos");
  $("tabDiscussions").classList.toggle("hidden", tabName !== "discussions");
  $("tabAll").classList.toggle("hidden", tabName !== "all");
  $("tabStudio").classList.toggle("hidden", tabName !== "studio");
}
document.querySelectorAll(".rtab").forEach((tab) => tab.addEventListener("click", () => switchResultTab(tab.dataset.rtab)));

function renderSourcePickers() {
  document.querySelectorAll(".src-pick").forEach((btn) => {
    btn.classList.toggle("active", selectedSources.has(btn.dataset.src));
  });
}
document.querySelectorAll(".src-pick").forEach((btn) => {
  btn.addEventListener("click", () => {
    const src = btn.dataset.src;
    if (src === "all") {
      selectedSources = new Set(["all"]);
    } else {
      selectedSources.delete("all");
      if (selectedSources.has(src)) selectedSources.delete(src);
      else selectedSources.add(src);
      if (selectedSources.size === 0) selectedSources.add("all");
    }
    renderSourcePickers();
  });
});

function getSelectedSourcesList() {
  return selectedSources.has("all") ? null : Array.from(selectedSources);
}

async function loadHealth() {
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    if (!data.ok) return;
    const sources = data.available_sources || [];
    healthBadges.textContent = `${sources.length} nguồn sẵn sàng`;
    const usage = data.usage || {};
    if (usage.scrapecreators_exhausted) {
      apiKeyBtn.classList.add("btn-warn");
      apiKeyBtnLabel.textContent = "Hết credit";
      apiWarningBanner.classList.remove("hidden");
    } else {
      apiKeyBtn.classList.remove("btn-warn");
      const runs = usage.scrapecreators_runs || 0;
      apiKeyBtnLabel.textContent = runs > 0 ? `API (${runs})` : "API";
    }
  } catch (_) {}
}

const AI_PROVIDER_LABELS = {
  auto: "Tự động (Gemini → OpenAI → Grok)",
  gemini: "Google Gemini 2.5",
  openai: "OpenAI GPT-4o mini",
  xai: "xAI Grok",
};

async function loadSettings() {
  try {
    const res = await fetch("/api/settings");
    const data = await res.json();
    if (aiProviderSelect && data.ai_provider) {
      aiProviderSelect.value = data.ai_provider;
    }
  } catch (_) {}
}

if (aiProviderSelect) {
  aiProviderSelect.addEventListener("change", async () => {
    const val = aiProviderSelect.value;
    try {
      const res = await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ai_provider: val }),
      });
      if (res.ok) {
        showToast(`Đã chọn AI ưu tiên: ${AI_PROVIDER_LABELS[val] || val}`, "bot");
      }
    } catch (err) {
      showToast(err.message, "alert-circle");
    }
  });
}

async function loadHomeRecent() {
  try {
    const res = await fetch("/api/history");
    const data = await res.json();
    const rich = (data.rich || []).slice(0, 4);
    if (!rich.length) {
      homeRecentBlock.classList.add("hidden");
      return;
    }
    homeRecentBlock.classList.remove("hidden");
    homeRecentList.innerHTML = rich
      .map((it) => {
        const dt = new Date(it.created_at * 1000).toLocaleDateString("vi-VN");
        return `
          <button type="button" class="recent-chip-card" data-home-rich="${escapeHtml(it.rich_id)}">
            <span class="recent-chip-title">${escapeHtml(it.topic)}</span>
            <span class="recent-chip-meta">${escapeHtml(dt)}</span>
          </button>
        `;
      })
      .join("");
    homeRecentList.querySelectorAll("[data-home-rich]").forEach((btn) => {
      btn.addEventListener("click", () => loadRichHistory(btn.dataset.homeRich));
    });
  } catch (_) {}
}

document.querySelectorAll(".depth-pill").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".depth-pill").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    currentDepth = btn.dataset.depth;
  });
});

document.querySelectorAll(".chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    if (btn.classList.contains("compare-chip")) {
      switchMode("compare");
      topicAInput.value = btn.dataset.a;
      topicBInput.value = btn.dataset.b;
      searchForm.requestSubmit();
    } else {
      switchMode("single");
      topicInput.value = btn.dataset.topic;
      searchForm.requestSubmit();
    }
  });
});

function getAdvancedOpts() {
  return {
    days: Number(daysSelect ? daysSelect.value : 30) || 30,
    register: registerSelect ? registerSelect.value : "default",
    corpus_dir: corpusDirInput ? corpusDirInput.value.trim() : "",
    x_handle: xHandleInput ? xHandleInput.value.trim() : "",
  };
}

async function startResearch(topic, depth = currentDepth) {
  switchMode("single");
  topicInput.value = topic;
  const opts = getAdvancedOpts();
  const payload = {
    topic,
    depth,
    sources: getSelectedSourcesList(),
    ...opts,
    x_handle: topic.startsWith("@") ? topic : "",
  };
  await launchJob("/api/research", payload, `Đang tổng hợp: "${topic}"`);
}

searchForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const sources = getSelectedSourcesList();
  const opts = getAdvancedOpts();
  if (currentMode === "compare") {
    const topic_a = topicAInput.value.trim();
    const topic_b = topicBInput.value.trim();
    if (!topic_a || !topic_b) return;
    await launchJob("/api/compare", { topic_a, topic_b, depth: currentDepth, sources, days: opts.days, register: opts.register }, `Đang so sánh: ${topic_a} vs ${topic_b}`);
  } else if (currentMode === "company") {
    const company = companyInput.value.trim();
    if (!company) return;
    await launchJob(
      "/api/company",
      {
        company,
        depth: currentDepth,
        days: opts.days,
        register: opts.register,
        hiring_signals: companyHiringCheck.checked,
        with_competitors: companyCompCheck.checked,
        competitors_list: companyCompListInput.value.trim(),
      },
      `Đang phân tích doanh nghiệp: ${company}`
    );
  } else if (currentMode === "trending") {
    const domain = trendingDomainInput.value.trim();
    const label = domain ? `Đang quét xu hướng: "${domain}"` : "Đang quét xu hướng hot 30 ngày qua...";
    await launchJob("/api/trending", { domain, depth: currentDepth }, label);
  } else {
    const topic = topicInput.value.trim();
    if (!topic && !opts.x_handle) return;
    const displayLabel = topic || `@${opts.x_handle.replace(/^@+/, "")}`;
    await launchJob("/api/research", { topic, depth: currentDepth, sources, ...opts }, `Đang tổng hợp: "${displayLabel}"`);
  }
});

function setRunningState(running) {
  submitBtn.disabled = running;
  compareSubmitBtn.disabled = running;
  companySubmitBtn.disabled = running;
  trendingSubmitBtn.disabled = running;
}

function updateStepTrack(logs) {
  const txt = (logs || []).join("\n").toLowerCase();
  const s1 = $("step1");
  const s2 = $("step2");
  const s3 = $("step3");
  s1.className = "step-item active";
  s2.className = "step-item";
  s3.className = "step-item";
  if (txt.includes("finding patterns") || txt.includes("organizing") || txt.includes("relevance") || txt.includes("enriching")) {
    s1.className = "step-item done";
    s2.className = "step-item active";
  }
  if (txt.includes("tóm tắt") || txt.includes("so sánh") || txt.includes("complete")) {
    s1.className = "step-item done";
    s2.className = "step-item done";
    s3.className = "step-item active";
  }
}

async function launchJob(endpoint, payload, titleText) {
  if (pollTimer) {
    clearInterval(pollTimer);
    pollTimer = null;
  }
  heroSection.classList.add("compact");
  setRunningState(true);
  errorSection.classList.add("hidden");
  resultsSection.classList.add("hidden");
  progressSection.classList.remove("hidden");
  progressTitle.textContent = titleText;
  progressSub.textContent = "Đang kết nối các nền tảng xã hội trong 30 ngày qua...";
  progressLogs.textContent = "";
  elapsedBadge.textContent = "0.0s";
  updateStepTrack([]);

  try {
    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Không thể khởi chạy tác vụ");
    currentJobId = data.job_id;
    pollTimer = setInterval(() => pollJob(currentJobId), 1000);
    await pollJob(currentJobId);
  } catch (err) {
    setRunningState(false);
    progressSection.classList.add("hidden");
    errorMessage.textContent = err.message;
    errorSection.classList.remove("hidden");
  }
}

cancelJobBtn.addEventListener("click", async () => {
  if (!currentJobId) return;
  cancelJobBtn.disabled = true;
  try {
    await fetch(`/api/jobs/${currentJobId}/cancel`, { method: "POST" });
  } catch (_) {}
  if (pollTimer) {
    clearInterval(pollTimer);
    pollTimer = null;
  }
  setRunningState(false);
  cancelJobBtn.disabled = false;
  progressSection.classList.add("hidden");
  showToast("Đã dừng tìm kiếm", "square");
});

async function pollJob(jobId) {
  try {
    const res = await fetch(`/api/jobs/${jobId}`);
    const job = await res.json();
    elapsedBadge.textContent = `${job.elapsed_seconds}s`;
    if (job.logs && job.logs.length) {
      progressLogs.textContent = job.logs.join("\n");
      progressLogs.scrollTop = progressLogs.scrollHeight;
      progressSub.textContent = job.logs[job.logs.length - 1];
      updateStepTrack(job.logs);
    }

    if (job.status === "done") {
      clearInterval(pollTimer);
      pollTimer = null;
      setRunningState(false);
      progressSection.classList.add("hidden");
      apiWarningBanner.classList.toggle("hidden", !job.api_warning);
      displayJob(job);
      loadHealth();
    } else if (job.status === "cancelled") {
      clearInterval(pollTimer);
      pollTimer = null;
      setRunningState(false);
      progressSection.classList.add("hidden");
    } else if (job.status === "error") {
      clearInterval(pollTimer);
      pollTimer = null;
      setRunningState(false);
      progressSection.classList.add("hidden");
      errorMessage.textContent = job.error || "Đã xảy ra lỗi không xác định.";
      errorSection.classList.remove("hidden");
    }
  } catch (err) {
    clearInterval(pollTimer);
    pollTimer = null;
    setRunningState(false);
    progressSection.classList.add("hidden");
    errorMessage.textContent = err.message;
    errorSection.classList.remove("hidden");
  }
}

function displayJob(job) {
  heroSection.classList.add("compact");
  currentJob = job;
  singleResultsContainer.classList.add("hidden");
  compareResultsContainer.classList.add("hidden");
  trendingResultsContainer.classList.add("hidden");
  batchResultsContainer.classList.add("hidden");
  diffResultsContainer.classList.add("hidden");
  competitorsResultsContainer.classList.add("hidden");

  if (job.mode === "compare") {
    renderCompareReport(job);
  } else if (job.mode === "company_competitors") {
    renderCompanyCompetitors(job);
  } else if (job.mode === "trending") {
    renderTrendingReport(job);
  } else if (job.mode === "watchlist_batch") {
    renderBatchReport(job);
  } else {
    renderReport(job.data, job.elapsed_seconds, job.ai_summary, job.quotes || [], job.insights || null);
  }
  refreshIcons();
}

function renderBrief(aiSummary, clusters) {
  if (aiSummary && aiSummary.available && aiSummary.text) {
    aiSummaryCard.classList.remove("hidden");
    aiProviderBadge.textContent = aiSummary.provider || "AI";
    aiSummaryBody.innerHTML = renderMarkdownSafe(aiSummary.text);
  } else if (clusters.length > 0) {
    aiSummaryCard.classList.remove("hidden");
    aiProviderBadge.textContent = "Tóm tắt tự động";
    const items = clusters.slice(0, 4).map((c) => `<li><strong>${escapeHtml(c.title)}</strong></li>`).join("");
    aiSummaryBody.innerHTML = `<ul>${items}</ul><p class="muted" style="margin-top:10px">Thêm <strong>GEMINI_API_KEY</strong>, <strong>OPENAI_API_KEY</strong> hoặc <strong>XAI_API_KEY</strong> trong mục API để nhận tóm tắt phân tích chuyên sâu bằng AI.</p>`;
  } else {
    aiSummaryCard.classList.add("hidden");
  }
}

function buildItemCard(item) {
  const info = sourceInfo(item.source);
  const eng = item.engagement || {};
  const metrics = [];
  if (eng.views) metrics.push(`<span class="metric-item"><i data-lucide="eye"></i>${fmtNum(eng.views)}</span>`);
  if (eng.likes) metrics.push(`<span class="metric-item"><i data-lucide="heart"></i>${fmtNum(eng.likes)}</span>`);
  if (eng.score || eng.points) metrics.push(`<span class="metric-item"><i data-lucide="arrow-up"></i>${fmtNum(eng.score || eng.points)}</span>`);
  if (eng.num_comments || eng.comments) metrics.push(`<span class="metric-item"><i data-lucide="message-circle"></i>${fmtNum(eng.num_comments || eng.comments)}</span>`);
  const dateText = item.published_at ? item.published_at.slice(0, 10) : "";
  const isSaved = savedBookmarkUrls.has(item.url);

  return `
    <article class="item-card">
      <div class="story-top">
        <span class="source-badge source-${escapeHtml(item.source)}">${escapeHtml(info.label)}</span>
        <span class="muted">${escapeHtml(dateText)}</span>
      </div>
      <h4 class="item-title">
        <a href="${escapeHtml(item.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(item.title || item.url)}</a>
      </h4>
      ${item.summary ? `<p class="clamp-2">${escapeHtml(item.summary)}</p><button type="button" class="expand-btn" onclick="this.previousElementSibling.classList.toggle('expanded'); this.textContent = this.previousElementSibling.classList.contains('expanded') ? 'Thu gọn' : 'Xem thêm'">Xem thêm</button>` : ""}
      <div class="card-footer">
        <div class="metrics-cluster">${metrics.join("")}</div>
        <div class="card-actions-right">
          <button
            type="button"
            class="bookmark-btn ${isSaved ? "saved" : ""}"
            data-bm-url="${escapeHtml(item.url)}"
            data-bm-title="${escapeHtml(item.title || item.url)}"
            data-bm-source="${escapeHtml(item.source || "")}"
            data-bm-summary="${escapeHtml((item.summary || "").slice(0, 240))}"
          ><i data-lucide="${isSaved ? "bookmark-check" : "bookmark"}"></i><span>${isSaved ? "Đã lưu" : "Lưu"}</span></button>
          <a class="open-link" href="${escapeHtml(item.url)}" target="_blank" rel="noopener noreferrer">Mở nguồn<i data-lucide="arrow-up-right"></i></a>
        </div>
      </div>
    </article>
  `;
}

const DEFAULT_QA_CHIPS = [
  { label: "Khen / chê gì nhất?", q: "Cộng đồng đang khen hay chê điểm gì nhiều nhất?" },
  { label: "Con số & mức giá?", q: "Những con số, mức giá hoặc sự kiện đáng chú ý nhất là gì?" },
  { label: "3 rủi ro lớn nhất?", q: "Tóm tắt 3 rủi ro hoặc tranh cãi lớn nhất" },
];

function renderSmartQaChips(questions) {
  if (!qaChipsRow) return;
  const qs = Array.isArray(questions) ? questions.map((x) => String(x || "").trim()).filter(Boolean).slice(0, 3) : [];
  const chips = qs.length ? qs.map((q) => ({ label: q, q })) : DEFAULT_QA_CHIPS;
  qaChipsRow.innerHTML = chips
    .map((c) => `<button type="button" class="qa-chip" data-q="${escapeHtml(c.q)}">${escapeHtml(c.label)}</button>`)
    .join("");
  qaChipsRow.querySelectorAll(".qa-chip").forEach((btn) => {
    btn.addEventListener("click", () => askFollowup(btn.dataset.q));
  });
}

function resetQaSession(suggestedQuestions = null) {
  qaHistory = [];
  if (followupAnswers) followupAnswers.innerHTML = "";
  if (clearQaBtn) clearQaBtn.classList.add("hidden");
  renderSmartQaChips(suggestedQuestions);
}

function setExportActionsVisible({ slides = true, csv = true, html = true, copy = true } = {}) {
  if (exportSlidesBtn) exportSlidesBtn.classList.toggle("hidden", !slides);
  if (exportCsvBtn) exportCsvBtn.classList.toggle("hidden", !csv);
  if (exportHtmlBtn) exportHtmlBtn.classList.toggle("hidden", !html);
  if (copySummaryBtn) copySummaryBtn.classList.toggle("hidden", !copy);
}

function renderInsights(insights) {
  if (!insights) {
    insightsBlock.classList.add("hidden");
    return;
  }
  const pos = Number(insights.positive_pct || 0);
  const neu = Number(insights.neutral_pct || 0);
  const neg = Number(insights.negative_pct || 0);
  const debates = Array.isArray(insights.debates) ? insights.debates.map((x) => String(x || "").trim()).filter(Boolean) : [];
  const actions = Array.isArray(insights.actions) ? insights.actions.map((x) => String(x || "").trim()).filter(Boolean) : [];
  const debatesHtml =
    debates.length || actions.length
      ? `
    <div class="debates-grid">
      <div class="insight-pill-card">
        <div class="insight-card-head">
          <span class="insight-icon tint-amber"><i data-lucide="scale"></i></span>
          <span class="insight-label">Điểm mâu thuẫn / Tranh cãi</span>
        </div>
        ${debates.length ? `<ul class="debate-list">${debates.map((d) => `<li>${escapeHtml(d)}</li>`).join("")}</ul>` : `<p class="muted">Chưa ghi nhận tranh cãi rõ rệt giữa các nguồn.</p>`}
      </div>
      <div class="insight-pill-card">
        <div class="insight-card-head">
          <span class="insight-icon tint-indigo"><i data-lucide="target"></i></span>
          <span class="insight-label">Khuyến nghị hành động</span>
        </div>
        ${actions.length ? `<ul class="debate-list">${actions.map((a) => `<li>${escapeHtml(a)}</li>`).join("")}</ul>` : `<p class="muted">Tiếp tục theo dõi thêm phản hồi cộng đồng.</p>`}
      </div>
    </div>`
      : "";

  insightsBlock.innerHTML = `
    <div class="sentiment-card">
      <div class="sentiment-head">
        <div class="chart-title" style="margin:0"><i data-lucide="activity"></i> Nhịp cảm xúc cộng đồng</div>
        <span class="sentiment-verdict">${escapeHtml(insights.verdict || "Đa chiều")}</span>
      </div>
      <div class="sentiment-bar">
        <div class="seg-pos" style="width:${pos}%" title="Tích cực: ${pos}%"></div>
        <div class="seg-neu" style="width:${neu}%" title="Trung lập: ${neu}%"></div>
        <div class="seg-neg" style="width:${neg}%" title="Lo ngại / Trái chiều: ${neg}%"></div>
      </div>
      <div class="chart-legend">
        <span class="legend-item"><span class="legend-dot seg-pos"></span>Tích cực ${pos}%</span>
        <span class="legend-item"><span class="legend-dot seg-neu"></span>Trung lập ${neu}%</span>
        <span class="legend-item"><span class="legend-dot seg-neg"></span>Lo ngại / Trái chiều ${neg}%</span>
        <span class="muted" style="margin-left:auto;font-size:11.5px">${escapeHtml(insights.provider || "")}</span>
      </div>
    </div>
    <div class="insights-grid">
      <div class="insight-pill-card">
        <div class="insight-card-head">
          <span class="insight-icon tint-indigo"><i data-lucide="trending-up"></i></span>
          <span class="insight-label">Xu hướng chính</span>
        </div>
        <p class="insight-text">${escapeHtml(insights.trend || "")}</p>
      </div>
      <div class="insight-pill-card">
        <div class="insight-card-head">
          <span class="insight-icon tint-emerald"><i data-lucide="lightbulb"></i></span>
          <span class="insight-label">Cơ hội / Điểm sáng</span>
        </div>
        <p class="insight-text">${escapeHtml(insights.opportunity || "")}</p>
      </div>
      <div class="insight-pill-card">
        <div class="insight-card-head">
          <span class="insight-icon tint-rose"><i data-lucide="shield-alert"></i></span>
          <span class="insight-label">Cảnh báo / Rủi ro</span>
        </div>
        <p class="insight-text">${escapeHtml(insights.risk || "")}</p>
      </div>
    </div>
    ${debatesHtml}
  `;
  insightsBlock.classList.remove("hidden");
  if (Array.isArray(insights.suggested_questions) && insights.suggested_questions.length) {
    renderSmartQaChips(insights.suggested_questions);
  }
  refreshIcons();
}

function renderCharts(results) {
  if (!results || !results.length) {
    chartsBlock.classList.add("hidden");
    return;
  }
  const counts = {};
  const dayCounts = {};
  results.forEach((r) => {
    counts[r.source] = (counts[r.source] || 0) + 1;
    const d = (r.published_at || "").slice(0, 10);
    if (d) dayCounts[d] = (dayCounts[d] || 0) + 1;
  });

  const total = results.length;
  const barSegments = Object.entries(counts)
    .map(([src, cnt]) => {
      const pct = ((cnt / total) * 100).toFixed(1);
      const info = sourceInfo(src);
      return `<div style="width:${pct}%;background:${info.color}" title="${info.label}: ${cnt}"></div>`;
    })
    .join("");

  const legend = Object.entries(counts)
    .map(([src, cnt]) => {
      const info = sourceInfo(src);
      return `<span class="legend-item"><span class="legend-dot" style="background:${info.color}"></span>${escapeHtml(info.label)} (${cnt})</span>`;
    })
    .join("");

  const sortedDays = Object.keys(dayCounts).sort().slice(-14);
  const maxDay = Math.max(1, ...sortedDays.map((d) => dayCounts[d]));
  const w = 320;
  const h = 64;
  const barW = sortedDays.length ? Math.max(8, Math.floor((w - 10) / sortedDays.length) - 4) : 16;
  const barsSvg = sortedDays
    .map((d, idx) => {
      const val = dayCounts[d];
      const bh = Math.max(6, Math.round((val / maxDay) * (h - 14)));
      const x = idx * (barW + 4) + 4;
      const y = h - bh - 4;
      return `<rect x="${x}" y="${y}" width="${barW}" height="${bh}" rx="3.5" fill="var(--primary)" opacity="0.88"><title>${d}: ${val} bài</title></rect>`;
    })
    .join("");

  chartsBlock.innerHTML = `
    <div class="chart-card">
      <div class="chart-title"><i data-lucide="pie-chart"></i> Tỷ trọng nguồn tin</div>
      <div class="stacked-bar">${barSegments}</div>
      <div class="chart-legend">${legend}</div>
    </div>
    <div class="chart-card">
      <div class="chart-title"><i data-lucide="bar-chart-3"></i> Nhịp độ thảo luận gần đây</div>
      ${sortedDays.length ? `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:66px">${barsSvg}</svg><div class="muted" style="font-size:11.5px;display:flex;justify-content:space-between"><span>${sortedDays[0]}</span><span>${sortedDays[sortedDays.length - 1]}</span></div>` : `<p class="muted">Chưa đủ dữ liệu ngày.</p>`}
    </div>
  `;
  chartsBlock.classList.remove("hidden");
}

function renderClustersHtml(clusters) {
  return clusters
    .slice(0, 5)
    .map((c) => {
      const badges = (c.sources || [])
        .map((s) => `<span class="source-badge source-${escapeHtml(s)}">${escapeHtml(sourceInfo(s).label)}</span>`)
        .join(" ");
      return `
        <article class="story-card">
          <div class="story-top">
            <div style="display:flex;gap:5px;flex-wrap:wrap">${badges}</div>
            <span class="muted">Tương tác: ${fmtNum(c.engagement_total || 0)}</span>
          </div>
          <h3 class="story-title">${escapeHtml(c.title)}</h3>
          ${c.summary ? `<p class="clamp-2">${escapeHtml(c.summary)}</p><button type="button" class="expand-btn" onclick="this.previousElementSibling.classList.toggle('expanded'); this.textContent = this.previousElementSibling.classList.contains('expanded') ? 'Thu gọn' : 'Xem thêm'">Xem thêm</button>` : ""}
        </article>
      `;
    })
    .join("");
}

function renderReport(report, elapsed, aiSummary, quotes, insights) {
  currentReport = report;
  activeFilter = "all";
  if (feedSearchInput) feedSearchInput.value = "";
  if (feedSortSelect) feedSortSelect.value = "relevance";
  studioOutputWrap.classList.add("hidden");
  studioTextarea.value = "";
  document.querySelectorAll(".studio-card-btn").forEach((b) => b.classList.remove("active"));

  singleResultsContainer.classList.remove("hidden");
  pinWatchlistBtn.classList.remove("hidden");
  translateViBtn.classList.remove("hidden");
  translateViBtn.innerHTML = `<i data-lucide="languages"></i><span>Dịch VI</span>`;
  setExportActionsVisible({ slides: true, csv: true, html: true, copy: true });
  followupBox.classList.remove("hidden");
  resetQaSession(insights && insights.suggested_questions ? insights.suggested_questions : null);
  switchResultTab("overview");

  resultTopic.textContent = report.query;
  const results = report.results || [];
  const clusters = report.clusters || [];

  let totalViews = 0;
  let totalLikes = 0;
  results.forEach((r) => {
    const eng = r.engagement || {};
    totalViews += Number(eng.views || 0);
    totalLikes += Number(eng.likes || eng.score || eng.points || 0);
  });

  const statsHtml = [
    `<span class="pulse-stat"><i data-lucide="layers"></i><strong>${results.length}</strong> nguồn tin</span>`,
    totalViews > 0 ? `<span class="pulse-stat"><i data-lucide="eye"></i><strong>${fmtNum(totalViews)}</strong> lượt xem</span>` : "",
    totalLikes > 0 ? `<span class="pulse-stat"><i data-lucide="heart"></i><strong>${fmtNum(totalLikes)}</strong> lượt thích</span>` : "",
    elapsed ? `<span class="pulse-stat"><i data-lucide="timer"></i>${elapsed}s</span>` : "",
  ].filter(Boolean);
  resultMeta.innerHTML = statsHtml.join("");

  renderBrief(aiSummary, clusters);
  if (insights) {
    renderInsights(insights);
  } else if (results.length > 0 && currentJob) {
    insightsBlock.classList.add("hidden");
    fetch("/api/insights", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ job_payload: currentJob }),
    })
      .then((r) => r.json())
      .then((ins) => {
        if (currentJob) currentJob.insights = ins;
        renderInsights(ins);
      })
      .catch(() => {});
  } else {
    insightsBlock.classList.add("hidden");
  }
  renderCharts(results);

  if (clusters.length > 0) {
    clustersBlock.classList.remove("hidden");
    clustersList.innerHTML = renderClustersHtml(clusters);
  } else {
    clustersBlock.classList.add("hidden");
  }

  if (quotes && quotes.length > 0) {
    quotesBlock.classList.remove("hidden");
    quotesList.innerHTML = quotes
      .slice(0, 4)
      .map(
        (q) => `
        <blockquote class="quote-card">
          <p class="quote-text">${escapeHtml(q.text)}</p>
          <a class="quote-author" href="${escapeHtml(q.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(q.author)} ↗</a>
        </blockquote>
      `
      )
      .join("");
  } else {
    quotesBlock.classList.add("hidden");
  }

  const videoItems = results.filter((r) => VIDEO_SOURCES.has(r.source));
  const discItems = results.filter((r) => DISC_SOURCES.has(r.source));
  cntVideos.textContent = videoItems.length ? `${videoItems.length}` : "";
  cntDisc.textContent = discItems.length ? `${discItems.length}` : "";
  cntAll.textContent = `${results.length}`;

  videosList.innerHTML = videoItems.length
    ? videoItems.map(buildItemCard).join("")
    : `<div class="item-card"><p class="muted">Không có video nào trong 30 ngày qua.</p></div>`;

  discussionsList.innerHTML = discItems.length
    ? discItems.map(buildItemCard).join("")
    : `<div class="item-card"><p class="muted">Không có thảo luận nào trong 30 ngày qua.</p></div>`;

  renderFilters(results);
  renderResultsList(results);
  resultsSection.classList.remove("hidden");
}

function renderCompareReport(job) {
  currentReport = null;
  compareResultsContainer.classList.remove("hidden");
  pinWatchlistBtn.classList.add("hidden");
  translateViBtn.classList.add("hidden");
  setExportActionsVisible({ slides: true, csv: true, html: true, copy: true });
  followupBox.classList.remove("hidden");
  resetQaSession(null);

  const a = (job.data && job.data.a) || {};
  const b = (job.data && job.data.b) || {};
  resultTopic.textContent = job.topic;
  resultMeta.innerHTML = `
    <span class="pulse-stat"><strong>A:</strong> ${(a.results || []).length} nguồn</span>
    <span class="pulse-stat"><strong>B:</strong> ${(b.results || []).length} nguồn</span>
    <span class="pulse-stat"><i data-lucide="timer"></i>${job.elapsed_seconds}s</span>
  `;

  if (job.ai_summary && job.ai_summary.available && job.ai_summary.text) {
    compareAiBox.classList.remove("hidden");
    compareAiBox.innerHTML = `
      <div class="card-kicker-row">
        <span class="kicker-tag"><i data-lucide="scale"></i> SO SÁNH NHANH</span>
        <span class="provider-pill">${escapeHtml(job.ai_summary.provider || "AI")}</span>
      </div>
      <div class="prose-body">${renderMarkdownSafe(job.ai_summary.text)}</div>
    `;
  } else {
    compareAiBox.classList.add("hidden");
  }

  const renderCol = (rep, tag) => {
    const items = rep.results || [];
    return `
      <div class="compare-col">
        <div class="compare-col-header">
          <div class="article-kicker">${tag}</div>
          <h3 style="margin:4px 0 2px">${escapeHtml(rep.query || "")}</h3>
          <p class="muted">${items.length} kết quả • ${(rep.clusters || []).length} chủ đề</p>
        </div>
        ${items.slice(0, 10).map(buildItemCard).join("") || '<div class="item-card"><p class="muted">Không có kết quả.</p></div>'}
      </div>
    `;
  };
  compareGrid.innerHTML = renderCol(a, "CHỦ ĐỀ A") + renderCol(b, "CHỦ ĐỀ B");
  resultsSection.classList.remove("hidden");
}

function renderTrendingReport(job) {
  currentReport = null;
  trendingResultsContainer.classList.remove("hidden");
  pinWatchlistBtn.classList.add("hidden");
  translateViBtn.classList.add("hidden");
  setExportActionsVisible({ slides: false, csv: false, html: true, copy: true });
  followupBox.classList.add("hidden");

  const rep = job.data || {};
  const items = rep.results || [];
  resultTopic.textContent = job.topic;
  resultMeta.innerHTML = `
    <span class="pulse-stat"><i data-lucide="flame"></i><strong>${items.length}</strong> chủ đề đang tăng nhiệt</span>
    <span class="pulse-stat"><i data-lucide="timer"></i>${job.elapsed_seconds}s</span>
  `;

  trendingList.innerHTML = items.length
    ? items
        .map((t) => {
          const badges = (t.sources || [])
            .map((s) => `<span class="source-badge source-${escapeHtml(s)}">${escapeHtml(sourceInfo(s).label)}</span>`)
            .join(" ");
          const firstUrl = (t.evidence_urls || [])[0] || "";
          return `
            <article class="story-card">
              <div class="story-top">
                <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">
                  <span class="trend-rank">#${escapeHtml(t.rank || "")}</span>
                  ${badges}
                </div>
                <span class="muted">${escapeHtml(t.momentum || "")}</span>
              </div>
              <h3 class="story-title">${escapeHtml(t.topic || "")}</h3>
              ${t.why_spiking ? `<p class="clamp-2 expanded">${escapeHtml(t.why_spiking)}</p>` : ""}
              ${t.top_comment ? `<p class="muted" style="font-style:italic">“${escapeHtml(t.top_comment)}”</p>` : ""}
              <div class="card-footer">
                ${firstUrl ? `<a class="open-link" href="${escapeHtml(firstUrl)}" target="_blank" rel="noopener noreferrer">Xem nguồn<i data-lucide="arrow-up-right"></i></a>` : "<span></span>"}
                <button type="button" class="action-pill" data-drill-topic="${escapeHtml(t.topic || "")}"><i data-lucide="search"></i><span>Nghiên cứu sâu</span></button>
              </div>
            </article>
          `;
        })
        .join("")
    : `<div class="item-card"><p class="muted">Không tìm thấy chủ đề nổi bật nào.</p></div>`;

  trendingList.querySelectorAll("[data-drill-topic]").forEach((btn) => {
    btn.addEventListener("click", () => startResearch(btn.dataset.drillTopic));
  });
  resultsSection.classList.remove("hidden");
}

function renderBatchReport(job) {
  currentReport = null;
  batchResultsContainer.classList.remove("hidden");
  pinWatchlistBtn.classList.add("hidden");
  translateViBtn.classList.add("hidden");
  setExportActionsVisible({ slides: false, csv: false, html: false, copy: false });
  followupBox.classList.add("hidden");

  const items = (job.data && job.data.items) || [];
  resultTopic.textContent = job.topic;
  resultMeta.innerHTML = `<span class="pulse-stat">Đã cập nhật <strong>${items.length}</strong> chủ đề trong ${job.elapsed_seconds}s</span>`;

  batchList.innerHTML = items
    .map(
      (it) => `
      <article class="story-card">
        <div class="story-top">
          <h3 class="story-title">${escapeHtml(it.topic)}</h3>
          ${it.error ? `<span class="muted" style="color:var(--rose)">Lỗi: ${escapeHtml(it.error)}</span>` : `<span class="muted">${it.count} kết quả mới</span>`}
        </div>
        ${it.rich_id ? `<div><button type="button" class="btn-primary btn-sm" data-open-rich="${escapeHtml(it.rich_id)}">Xem báo cáo chi tiết</button></div>` : ""}
      </article>
    `
    )
    .join("");

  batchList.querySelectorAll("[data-open-rich]").forEach((btn) => {
    btn.addEventListener("click", () => loadRichHistory(btn.dataset.openRich));
  });
  resultsSection.classList.remove("hidden");
}

function renderCompanyCompetitors(job) {
  currentReport = null;
  competitorsResultsContainer.classList.remove("hidden");
  pinWatchlistBtn.classList.add("hidden");
  translateViBtn.classList.add("hidden");
  setExportActionsVisible({ slides: false, csv: true, html: true, copy: true });
  followupBox.classList.add("hidden");

  const entities = (job.data && job.data.results) || [];
  resultTopic.textContent = job.topic;
  resultMeta.innerHTML = `
    <span class="pulse-stat"><i data-lucide="building-2"></i><strong>${entities.length}</strong> doanh nghiệp đối chiếu</span>
    <span class="pulse-stat"><i data-lucide="timer"></i>${job.elapsed_seconds}s</span>
  `;

  const aiHtml =
    job.ai_summary && job.ai_summary.available && job.ai_summary.text
      ? `<section class="brief-card" style="margin-bottom:18px"><div class="card-kicker-row"><span class="kicker-tag"><i data-lucide="building-2"></i> PHÂN TÍCH ĐỐI THỦ</span><span class="provider-pill">${escapeHtml(job.ai_summary.provider || "AI")}</span></div><div class="prose-body">${renderMarkdownSafe(job.ai_summary.text)}</div></section>`
      : "";

  const colsHtml = entities
    .map((ent, idx) => {
      const rep = ent.report || {};
      const items = rep.results || [];
      return `
        <div class="compare-col">
          <div class="compare-col-header">
            <div class="article-kicker">${idx === 0 ? "DOANH NGHIỆP CHÍNH" : `ĐỐI THỦ #${idx}`}</div>
            <h3 style="margin:4px 0 2px">${escapeHtml(ent.entity || rep.query || "")}</h3>
            <p class="muted">${items.length} kết quả • ${(rep.clusters || []).length} chủ đề</p>
          </div>
          ${items.slice(0, 8).map(buildItemCard).join("") || '<div class="item-card"><p class="muted">Không có kết quả.</p></div>'}
        </div>
      `;
    })
    .join("");

  competitorsResultsContainer.innerHTML = `${aiHtml}<div class="compare-grid">${colsHtml}</div>`;
  resultsSection.classList.remove("hidden");
}

function renderDiffReport(diff) {
  heroSection.classList.add("compact");
  currentJob = null;
  currentReport = null;
  singleResultsContainer.classList.add("hidden");
  compareResultsContainer.classList.add("hidden");
  trendingResultsContainer.classList.add("hidden");
  batchResultsContainer.classList.add("hidden");
  competitorsResultsContainer.classList.add("hidden");
  pinWatchlistBtn.classList.add("hidden");
  translateViBtn.classList.add("hidden");
  setExportActionsVisible({ slides: false, csv: false, html: false, copy: false });
  followupBox.classList.add("hidden");
  diffResultsContainer.classList.remove("hidden");

  const dOld = new Date((diff.old.created_at || 0) * 1000).toLocaleString("vi-VN");
  const dNew = new Date((diff.new.created_at || 0) * 1000).toLocaleString("vi-VN");
  resultTopic.textContent = `Biến động: ${diff.new.topic}`;
  resultMeta.innerHTML = `<span class="pulse-stat"><i data-lucide="git-compare-arrows"></i>${escapeHtml(dOld)} → ${escapeHtml(dNew)}</span>`;

  const fmtDelta = (v, suffix = "") => (v > 0 ? `<span class="delta-up">+${v}${suffix}</span>` : v < 0 ? `<span class="delta-down">${v}${suffix}</span>` : `<span>0${suffix}</span>`);
  const d = diff.deltas || {};

  const aiHtml =
    diff.ai_summary && diff.ai_summary.available && diff.ai_summary.text
      ? `<section class="brief-card" style="margin-bottom:18px"><div class="card-kicker-row"><span class="kicker-tag"><i data-lucide="sparkles"></i> TÓM TẮT BIẾN ĐỘNG</span><span class="provider-pill">${escapeHtml(diff.ai_summary.provider || "AI")}</span></div><div class="prose-body">${renderMarkdownSafe(diff.ai_summary.text)}</div></section>`
      : "";

  const emergingHtml = (diff.emerging_clusters || []).length
    ? diff.emerging_clusters.map((c) => `<article class="story-card"><h4 class="story-title">${escapeHtml(c.title)}</h4>${c.summary ? `<p class="muted">${escapeHtml(c.summary)}</p>` : ""}</article>`).join("")
    : `<div class="item-card"><p class="muted">Chưa ghi nhận cụm chủ đề hoàn toàn mới.</p></div>`;

  const fadedHtml = (diff.faded_clusters || []).length
    ? diff.faded_clusters.map((c) => `<article class="story-card"><h4 class="story-title">${escapeHtml(c.title)}</h4>${c.summary ? `<p class="muted">${escapeHtml(c.summary)}</p>` : ""}</article>`).join("")
    : `<div class="item-card"><p class="muted">Các chủ đề cũ vẫn còn đang được bàn luận.</p></div>`;

  diffResultsContainer.innerHTML = `
    ${aiHtml}
    <div class="delta-grid">
      <div class="delta-card">
        <div class="muted">Số nguồn tin</div>
        <div class="delta-val">${diff.new.metrics.count} (${fmtDelta(d.count)})</div>
        <div class="muted">Trước đó: ${diff.old.metrics.count}</div>
      </div>
      <div class="delta-card">
        <div class="muted">Cảm xúc Tích cực</div>
        <div class="delta-val">${diff.new.insights.positive_pct}% (${fmtDelta(d.positive_pct, "%")})</div>
        <div class="muted">${escapeHtml(diff.old.insights.verdict)} → ${escapeHtml(diff.new.insights.verdict)}</div>
      </div>
      <div class="delta-card">
        <div class="muted">Cảm xúc Lo ngại</div>
        <div class="delta-val">${diff.new.insights.negative_pct}% (${fmtDelta(d.negative_pct, "%")})</div>
        <div class="muted">Trước đó: ${diff.old.insights.negative_pct}%</div>
      </div>
    </div>
    <div class="compare-grid">
      <div class="compare-col">
        <div class="section-heading"><i data-lucide="trending-up"></i><h2>Chủ đề mới nổi lên</h2></div>
        ${emergingHtml}
      </div>
      <div class="compare-col">
        <div class="section-heading"><i data-lucide="trending-down"></i><h2>Chủ đề đã hạ nhiệt</h2></div>
        ${fadedHtml}
      </div>
    </div>
  `;
  resultsSection.classList.remove("hidden");
  refreshIcons();
}

function renderFilters(results) {
  const counts = {};
  results.forEach((r) => { counts[r.source] = (counts[r.source] || 0) + 1; });
  const pills = [`<button class="filter-pill ${activeFilter === "all" ? "active" : ""}" data-src="all">Tất cả (${results.length})</button>`];
  Object.entries(counts).forEach(([src, cnt]) => {
    const info = sourceInfo(src);
    pills.push(`<button class="filter-pill ${activeFilter === src ? "active" : ""}" data-src="${escapeHtml(src)}">${escapeHtml(info.label)} (${cnt})</button>`);
  });
  sourceFilters.innerHTML = pills.join("");
  sourceFilters.querySelectorAll(".filter-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      activeFilter = btn.dataset.src;
      renderFilters(results);
      renderResultsList(results);
    });
  });
}

function renderResultsList(results) {
  const q = feedSearchInput ? feedSearchInput.value.trim().toLowerCase() : "";
  const sortMode = feedSortSelect ? feedSortSelect.value : "relevance";

  let filtered = activeFilter === "all" ? [...results] : results.filter((r) => r.source === activeFilter);
  if (q) {
    filtered = filtered.filter((r) => `${r.title || ""} ${r.summary || ""} ${r.source || ""}`.toLowerCase().includes(q));
  }

  if (sortMode === "views") {
    filtered.sort((a, b) => Number((b.engagement || {}).views || 0) - Number((a.engagement || {}).views || 0));
  } else if (sortMode === "likes") {
    const score = (x) => Number((x.engagement || {}).likes || (x.engagement || {}).score || (x.engagement || {}).points || 0);
    filtered.sort((a, b) => score(b) - score(a));
  } else if (sortMode === "comments") {
    const cmts = (x) => Number((x.engagement || {}).num_comments || (x.engagement || {}).comments || 0);
    filtered.sort((a, b) => cmts(b) - cmts(a));
  } else if (sortMode === "newest") {
    filtered.sort((a, b) => String(b.published_at || "").localeCompare(String(a.published_at || "")));
  }

  resultsList.innerHTML = filtered.length
    ? filtered.map(buildItemCard).join("")
    : `<div class="item-card"><p class="muted">Không có kết quả nào phù hợp bộ lọc / từ khóa này.</p></div>`;
  refreshIcons();
}

feedSearchInput.addEventListener("input", () => {
  if (currentReport) renderResultsList(currentReport.results || []);
});
feedSortSelect.addEventListener("change", () => {
  if (currentReport) renderResultsList(currentReport.results || []);
});

exportSlidesBtn.addEventListener("click", () => {
  if (!currentJob) return;
  let url = "";
  if (currentJob.id) url = `/api/jobs/${currentJob.id}/export-slides`;
  else if (currentJob.rich_id) url = `/api/history/rich/${encodeURIComponent(currentJob.rich_id)}/export-slides`;
  if (url) window.open(url, "_blank", "noopener");
});
exportCsvBtn.addEventListener("click", () => {
  if (!currentJob) return;
  if (currentJob.id) window.location.href = `/api/jobs/${currentJob.id}/export-csv`;
  else if (currentJob.rich_id) window.location.href = `/api/history/rich/${encodeURIComponent(currentJob.rich_id)}/export-csv`;
});
exportHtmlBtn.addEventListener("click", () => {
  if (!currentJob) return;
  if (currentJob.id) window.location.href = `/api/jobs/${currentJob.id}/export-html`;
  else if (currentJob.rich_id) window.location.href = `/api/history/rich/${encodeURIComponent(currentJob.rich_id)}/export-html`;
});
printPdfBtn.addEventListener("click", () => window.print());

translateViBtn.addEventListener("click", async () => {
  if (!currentReport || !currentReport.results || !currentReport.results.length) return;
  translateViBtn.disabled = true;
  translateViBtn.innerHTML = `<i data-lucide="loader-2"></i><span>Đang dịch...</span>`;
  refreshIcons();
  try {
    const clusters = currentReport.clusters || [];
    const payloadItems = [
      ...clusters.slice(0, 5).map((c, idx) => ({ id: `c_${idx}`, title: c.title || "", summary: c.summary || "" })),
      ...currentReport.results.slice(0, 15).map((r, idx) => ({ id: r.candidate_id || `r_${idx}`, title: r.title || "", summary: r.summary || "" })),
    ];
    const res = await fetch("/api/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ items: payloadItems }),
    });
    const data = await res.json();
    const map = data.translations || {};
    clusters.slice(0, 5).forEach((c, idx) => {
      const m = map[`c_${idx}`];
      if (m) {
        if (m.title) c.title = m.title;
        if (m.summary) c.summary = m.summary;
      }
    });
    currentReport.results.slice(0, 15).forEach((r, idx) => {
      const m = map[r.candidate_id || `r_${idx}`];
      if (m) {
        if (m.title) r.title = m.title;
        if (m.summary) r.summary = m.summary;
      }
    });
    if (clusters.length > 0) clustersList.innerHTML = renderClustersHtml(clusters);
    const videoItems = currentReport.results.filter((r) => VIDEO_SOURCES.has(r.source));
    const discItems = currentReport.results.filter((r) => DISC_SOURCES.has(r.source));
    videosList.innerHTML = videoItems.length ? videoItems.map(buildItemCard).join("") : `<div class="item-card"><p class="muted">Không có video nào.</p></div>`;
    discussionsList.innerHTML = discItems.length ? discItems.map(buildItemCard).join("") : `<div class="item-card"><p class="muted">Không có thảo luận nào.</p></div>`;
    renderResultsList(currentReport.results);
    translateViBtn.innerHTML = `<i data-lucide="check"></i><span>Đã dịch</span>`;
    showToast("Đã dịch xong nội dung sang tiếng Việt");
  } catch (err) {
    showToast(err.message, "alert-circle");
    translateViBtn.innerHTML = `<i data-lucide="languages"></i><span>Dịch VI</span>`;
  } finally {
    translateViBtn.disabled = false;
    refreshIcons();
  }
});

async function askFollowup(question) {
  if (!question || !currentJob) return;
  followupBtn.disabled = true;
  const pending = document.createElement("div");
  pending.className = "qa-item";
  pending.innerHTML = `
    <div class="story-top" style="margin-bottom:6px">
      <strong style="font-size:14px">${escapeHtml(question)}</strong>
      <span class="provider-pill">Đang phân tích...</span>
    </div>
    <div class="muted">AI đang đọc báo cáo &amp; ngữ cảnh cuộc trò chuyện...</div>
  `;
  followupAnswers.appendChild(pending);
  followupInput.value = "";
  try {
    const res = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        job_id: currentJob.id || "",
        job_payload: currentJob,
        history: qaHistory,
      }),
    });
    const data = await res.json();
    const answerText = data.answer || data.error || "";
    pending.innerHTML = `
      <div class="story-top" style="margin-bottom:6px">
        <strong style="font-size:14px">${escapeHtml(question)}</strong>
        <span class="provider-pill">${escapeHtml(data.provider || "")}</span>
      </div>
      <div class="prose-body">${renderMarkdownSafe(answerText)}</div>
    `;
    if (res.ok && data.answer) {
      qaHistory.push({ role: "user", text: question });
      qaHistory.push({ role: "assistant", text: data.answer });
      if (qaHistory.length > 12) qaHistory = qaHistory.slice(-12);
    }
    if (clearQaBtn) clearQaBtn.classList.remove("hidden");
  } catch (err) {
    pending.innerHTML = `
      <div class="story-top" style="margin-bottom:6px">
        <strong style="font-size:14px">${escapeHtml(question)}</strong>
        <span class="provider-pill">Lỗi</span>
      </div>
      <div class="muted">${escapeHtml(err.message)}</div>
    `;
  } finally {
    followupBtn.disabled = false;
  }
}

followupForm.addEventListener("submit", (e) => {
  e.preventDefault();
  askFollowup(followupInput.value.trim());
});
if (clearQaBtn) {
  clearQaBtn.addEventListener("click", () => {
    qaHistory = [];
    followupAnswers.innerHTML = "";
    clearQaBtn.classList.add("hidden");
    showToast("Đã xóa lịch sử chat báo cáo này");
  });
}
renderSmartQaChips(null);

pinWatchlistBtn.addEventListener("click", async () => {
  if (!currentReport) return;
  await fetch("/api/watchlist", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic: currentReport.query, depth: currentDepth }),
  });
  showToast(`Đã thêm "${currentReport.query}" vào Watchlist`, "star");
});

copySummaryBtn.addEventListener("click", async () => {
  if (!currentJob) return;
  const lines = [`# ${currentJob.topic} (30 ngày qua)`, ""];
  if (currentJob.ai_summary && currentJob.ai_summary.text) lines.push(currentJob.ai_summary.text, "");
  if (currentReport) (currentReport.clusters || []).slice(0, 6).forEach((c, i) => lines.push(`${i + 1}. ${c.title}`));
  await navigator.clipboard.writeText(lines.join("\n"));
  showToast("Đã sao chép tóm tắt vào clipboard");
});

// History Modal
async function loadRichHistory(richId) {
  const res = await fetch(`/api/history/rich/${encodeURIComponent(richId)}`);
  if (!res.ok) return;
  const saved = await res.json();
  historyModal.classList.add("hidden");
  displayJob(saved);
}

async function openHistory() {
  historyModal.classList.remove("hidden");
  historyList.innerHTML = `<li class="history-item">Đang tải...</li>`;
  try {
    const res = await fetch("/api/history");
    const data = await res.json();
    const rich = data.rich || [];
    const md = data.md || [];
    const singleRich = rich.filter((r) => r.mode === "single");
    if (singleRich.length >= 2) {
      historyDiffBar.classList.remove("hidden");
      const optsHtml = singleRich
        .map((it) => {
          const dt = new Date(it.created_at * 1000).toLocaleDateString("vi-VN");
          return `<option value="${escapeHtml(it.rich_id)}">${escapeHtml(it.topic)} (${dt})</option>`;
        })
        .join("");
      diffOldSelect.innerHTML = optsHtml;
      diffNewSelect.innerHTML = optsHtml;
      diffOldSelect.selectedIndex = 1;
      diffNewSelect.selectedIndex = 0;
    } else {
      historyDiffBar.classList.add("hidden");
    }
    if (!rich.length && !md.length) {
      historyList.innerHTML = `<li class="history-item">Chưa có báo cáo nào.</li>`;
      return;
    }
    const richHtml = rich
      .map((it) => {
        const dt = new Date(it.created_at * 1000).toLocaleString("vi-VN");
        return `<li class="history-item" data-rich-id="${escapeHtml(it.rich_id)}"><strong>${escapeHtml(it.topic)}</strong><div class="muted">${escapeHtml(dt)}</div></li>`;
      })
      .join("");
    const mdHtml = md.map((it) => `<li class="history-item" data-md-name="${escapeHtml(it.name)}">${escapeHtml(it.name)}</li>`).join("");
    historyList.innerHTML = richHtml + mdHtml;

    historyList.querySelectorAll("[data-rich-id]").forEach((li) => {
      li.addEventListener("click", () => loadRichHistory(li.dataset.richId));
    });
    historyList.querySelectorAll("[data-md-name]").forEach((li) => {
      li.addEventListener("click", async () => {
        historyList.querySelectorAll(".history-item").forEach((x) => x.classList.remove("active"));
        li.classList.add("active");
        historyPreview.innerHTML = `<p class="muted">Đang tải...</p>`;
        const r = await fetch(`/api/history/${encodeURIComponent(li.dataset.mdName)}`);
        const d = await r.json();
        historyPreview.innerHTML = renderMarkdownSafe(d.content || d.error || "");
      });
    });
  } catch (err) {
    historyList.innerHTML = `<li class="history-item">Lỗi: ${escapeHtml(err.message)}</li>`;
  }
}

historyBtn.addEventListener("click", openHistory);
closeHistoryBtn.addEventListener("click", () => historyModal.classList.add("hidden"));
historyBackdrop.addEventListener("click", () => historyModal.classList.add("hidden"));

runDiffBtn.addEventListener("click", async () => {
  const old_id = diffOldSelect.value;
  const new_id = diffNewSelect.value;
  if (!old_id || !new_id || old_id === new_id) {
    showToast("Hãy chọn 2 báo cáo khác nhau để so sánh", "alert-circle");
    return;
  }
  runDiffBtn.disabled = true;
  try {
    const r = await fetch("/api/history/diff", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ old_id, new_id }),
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.error || "Không thể so sánh");
    historyModal.classList.add("hidden");
    renderDiffReport(d);
  } catch (err) {
    showToast(err.message, "alert-circle");
  } finally {
    runDiffBtn.disabled = false;
  }
});

// Doctor Modal
async function loadDoctor(live = false) {
  doctorSummaryBox.textContent = live ? "Đang chạy kiểm tra trực tiếp từng nguồn (mất ~10s)..." : "Đang tải chẩn đoán...";
  doctorSourcesList.innerHTML = "";
  doctorProbeBtn.disabled = true;
  try {
    const res = await fetch(`/api/doctor${live ? "?live=1" : ""}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Lỗi chạy Doctor");
    const entries = Object.entries(data.sources || {});
    const working = entries.filter(([, s]) => s.audit_state === "working").length;
    const broken = entries.filter(([, s]) => s.audit_state === "not-working").length;
    doctorSummaryBox.innerHTML = `<strong>Engine v${escapeHtml(data.engine_version || "")}:</strong> ${working} nguồn hoạt động tốt • ${broken} nguồn báo lỗi • ${entries.length} tổng cộng.`;

    const order = { "not-working": 0, working: 1, "turned-on-unverified": 2, "could-be-on": 3 };
    entries.sort((a, b) => (order[a[1].audit_state] ?? 9) - (order[b[1].audit_state] ?? 9));

    doctorSourcesList.innerHTML = entries
      .map(([name, info]) => {
        const st = info.audit_state || "could-be-on";
        const badgeCls = st === "working" ? "doc-working" : st === "not-working" ? "doc-error" : st === "turned-on-unverified" ? "doc-warn" : "doc-off";
        const badgeTxt = st === "working" ? "Hoạt động" : st === "not-working" ? "Lỗi" : st === "turned-on-unverified" ? "Đã bật" : "Chưa bật";
        return `
          <div class="stack-row">
            <div class="stack-row-head">
              <strong>${escapeHtml(sourceInfo(name).label)}</strong>
              <span class="doc-badge ${badgeCls}">${badgeTxt}</span>
            </div>
            ${info.detail ? `<p class="muted">${escapeHtml(info.detail)}</p>` : ""}
            ${st !== "working" && info.fix ? `<p class="muted" style="font-size:12px">Cách khắc phục: ${escapeHtml(info.fix)}</p>` : ""}
          </div>
        `;
      })
      .join("");
  } catch (err) {
    doctorSummaryBox.textContent = `Lỗi: ${err.message}`;
  } finally {
    doctorProbeBtn.disabled = false;
  }
}

doctorOpenBtn.addEventListener("click", () => {
  doctorModal.classList.remove("hidden");
  loadDoctor(false);
});
doctorProbeBtn.addEventListener("click", () => loadDoctor(true));
closeDoctorBtn.addEventListener("click", () => doctorModal.classList.add("hidden"));
doctorBackdrop.addEventListener("click", () => doctorModal.classList.add("hidden"));

async function copyTextToClipboard(text) {
  if (navigator.clipboard && navigator.clipboard.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      return;
    } catch (_) {}
  }
  const ta = document.createElement("textarea");
  ta.value = text;
  ta.style.position = "fixed";
  ta.style.opacity = "0";
  document.body.appendChild(ta);
  ta.select();
  document.execCommand("copy");
  ta.remove();
}

// API Key Modal
async function openApiKeyModal() {
  apiKeyModal.classList.remove("hidden");
  apiKeysList.innerHTML = `<p class="muted">Đang tải...</p>`;
  try {
    const res = await fetch("/api/keys");
    const data = await res.json();
    const usage = data.usage || {};
    const statusText = usage.scrapecreators_exhausted
      ? "Đã báo hết credit (HTTP 402) — hãy dán key mới bên dưới."
      : `Đang hoạt động • Đã chạy ${usage.scrapecreators_runs || 0} lượt với key hiện tại (${escapeHtml(usage.last_key_mask || "chưa rõ")}).`;
    apiUsageBox.innerHTML = `<strong>ScrapeCreators:</strong> ${statusText}`;

    apiKeysList.innerHTML = (data.keys || [])
      .map(
        (k) => `
        <div class="stack-row">
          <div class="stack-row-head">
            <div><strong>${escapeHtml(k.label)}</strong> <span class="muted">(${escapeHtml(k.free_note)})</span></div>
            <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
              ${k.present ? `<button type="button" class="action-pill" style="padding:3px 9px;font-size:11.5px" data-copy-key="${escapeHtml(k.name)}" title="Sao chép API key vào clipboard">Copy</button>` : ""}
              ${k.present ? `<button type="button" class="action-pill" style="padding:3px 9px;font-size:11.5px" data-test-key="${escapeHtml(k.name)}">Test</button>` : ""}
              ${k.present ? `<button type="button" class="btn-danger-ghost" style="padding:3px 9px;font-size:11.5px" data-del-key="${escapeHtml(k.name)}" title="Xóa API key này khỏi cấu hình">Xóa</button>` : ""}
              <span class="api-key-status ${k.present ? "" : "missing"}">${k.present ? `${k.source === "env" ? "Env: " : "Đã lưu: "}${escapeHtml(k.masked)}` : "Chưa có"}</span>
            </div>
          </div>
          <div class="qa-input-row">
            <input type="password" data-key-input="${escapeHtml(k.name)}" placeholder="Dán ${escapeHtml(k.name)} mới..." />
            <button type="button" class="action-pill" data-save-key="${escapeHtml(k.name)}">${k.present ? "Thay key" : "Lưu key"}</button>
          </div>
        </div>
      `
      )
      .join("");

    apiKeysList.querySelectorAll("[data-copy-key]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const keyName = btn.dataset.copyKey;
        const origText = btn.textContent;
        btn.disabled = true;
        try {
          const r = await fetch("/api/keys/reveal", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ key_name: keyName }),
          });
          const d = await r.json();
          if (!r.ok || !d.value) throw new Error(d.error || "Không thể lấy API key");
          await copyTextToClipboard(d.value);
          btn.textContent = "Đã copy";
          showToast(`Đã sao chép ${keyName} vào clipboard`, "copy");
          setTimeout(() => { btn.textContent = origText; }, 1400);
        } catch (err) {
          showToast(err.message, "alert-circle");
        } finally {
          btn.disabled = false;
        }
      });
    });

    apiKeysList.querySelectorAll("[data-test-key]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const keyName = btn.dataset.testKey;
        const origText = btn.textContent;
        btn.disabled = true;
        btn.textContent = "Đang test...";
        try {
          const r = await fetch("/api/keys/test", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ key_name: keyName }),
          });
          const d = await r.json();
          const ms = d.latency_ms ? ` (${d.latency_ms}ms)` : "";
          if (d.ok) {
            showToast(`✓ ${keyName}: ${d.message}${ms}`, "check");
          } else {
            showToast(`✗ ${keyName}: ${d.message || "Kết nối thất bại"}${ms}`, "alert-circle");
          }
        } catch (err) {
          showToast(`✗ ${keyName}: ${err.message}`, "alert-circle");
        } finally {
          btn.disabled = false;
          btn.textContent = origText;
        }
      });
    });

    apiKeysList.querySelectorAll("[data-del-key]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const keyName = btn.dataset.delKey;
        if (!window.confirm(`Bạn có chắc muốn xóa ${keyName} khỏi cấu hình?`)) return;
        btn.disabled = true;
        try {
          const r = await fetch(`/api/keys/${encodeURIComponent(keyName)}`, { method: "DELETE" });
          const d = await r.json();
          if (!r.ok) throw new Error(d.error || "Không thể xóa key");
          if (keyName === "SCRAPECREATORS_API_KEY") apiWarningBanner.classList.add("hidden");
          showToast(`Đã xóa ${keyName}`, "trash-2");
          await loadHealth();
          await openApiKeyModal();
        } catch (err) {
          showToast(err.message, "alert-circle");
          btn.disabled = false;
        }
      });
    });

    apiKeysList.querySelectorAll("[data-save-key]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const keyName = btn.dataset.saveKey;
        const input = apiKeysList.querySelector(`[data-key-input="${keyName}"]`);
        const val = input.value.trim();
        if (!val) return;
        btn.disabled = true;
        try {
          const r = await fetch("/api/keys", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ key_name: keyName, key_value: val }),
          });
          const d = await r.json();
          if (!r.ok) throw new Error(d.error || "Lỗi lưu key");
          apiWarningBanner.classList.add("hidden");
          showToast(`Đã lưu ${keyName}`);
          await loadHealth();
          await openApiKeyModal();
        } catch (err) {
          showToast(err.message, "alert-circle");
          btn.disabled = false;
        }
      });
    });

    renderKeyPoolList(data.pool || {});
  } catch (err) {
    apiKeysList.innerHTML = `<p class="muted">Lỗi: ${escapeHtml(err.message)}</p>`;
  }
}

function renderKeyPoolList(pool) {
  const rows = [];
  Object.entries(pool).forEach(([kname, list]) => {
    (list || []).forEach((item) => {
      rows.push(`
        <div class="stack-row">
          <div class="stack-row-head">
            <div>
              <strong>${escapeHtml(kname)}</strong>
              <span class="muted"> • ${escapeHtml(item.masked)}</span>
            </div>
            <div style="display:flex;gap:6px;align-items:center">
              ${item.active ? `<span class="api-key-status">Đang dùng</span>` : `<button type="button" class="action-pill" data-pool-act="${escapeHtml(kname)}" data-pool-idx="${item.index}">Dùng ngay</button>`}
              <button type="button" class="action-pill" style="padding:4px 9px;font-size:12px" data-pool-copy="${escapeHtml(kname)}" data-pool-idx="${item.index}">Copy</button>
              <button type="button" class="btn-danger-ghost" style="padding:4px 9px;font-size:12px" data-pool-del="${escapeHtml(kname)}" data-pool-idx="${item.index}">Xóa</button>
            </div>
          </div>
        </div>
      `);
    });
  });
  keyPoolList.innerHTML = rows.length ? rows.join("") : `<p class="muted">Chưa có key dự phòng nào. Thêm 2-3 key để tự chuyển khi hết credit.</p>`;

  keyPoolList.querySelectorAll("[data-pool-act]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await fetch("/api/key-pool", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ key_name: btn.dataset.poolAct, action: "activate", index: Number(btn.dataset.poolIdx) }),
      });
      showToast("Đã kích hoạt key từ kho dự phòng");
      await loadHealth();
      await openApiKeyModal();
    });
  });
  keyPoolList.querySelectorAll("[data-pool-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      try {
        const r = await fetch("/api/keys/reveal", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ key_name: btn.dataset.poolCopy, pool_index: Number(btn.dataset.poolIdx) }),
        });
        const d = await r.json();
        if (!r.ok || !d.value) throw new Error(d.error || "Không thể lấy key");
        await copyTextToClipboard(d.value);
        showToast(`Đã sao chép key dự phòng ${btn.dataset.poolCopy}`, "copy");
      } catch (err) {
        showToast(err.message, "alert-circle");
      }
    });
  });
  keyPoolList.querySelectorAll("[data-pool-del]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await fetch(`/api/key-pool/${btn.dataset.poolDel}/${btn.dataset.poolIdx}`, { method: "DELETE" });
      await openApiKeyModal();
    });
  });
}

addPoolKeyBtn.addEventListener("click", async () => {
  const key_name = poolKeyNameSelect.value;
  const key_value = poolKeyValInput.value.trim();
  if (!key_value) return;
  const r = await fetch("/api/key-pool", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ key_name, key_value, action: "add" }),
  });
  if (r.ok) {
    poolKeyValInput.value = "";
    showToast(`Đã thêm key dự phòng cho ${key_name}`);
    await openApiKeyModal();
  }
});

apiKeyBtn.addEventListener("click", openApiKeyModal);
switchApiQuickBtn.addEventListener("click", openApiKeyModal);
closeApiKeyBtn.addEventListener("click", () => apiKeyModal.classList.add("hidden"));
apiKeyBackdrop.addEventListener("click", () => apiKeyModal.classList.add("hidden"));

// Watchlist Modal + Daily Schedule
async function openWatchlistModal() {
  watchlistModal.classList.remove("hidden");
  await Promise.all([renderWatchlist(), renderScheduleBar()]);
}

async function renderScheduleBar() {
  try {
    const res = await fetch("/api/schedule");
    const st = await res.json();
    if (st.supported === false) {
      scheduleBar.innerHTML = `<strong>Tự động chạy mỗi ngày:</strong> <span class="muted">Lịch Windows Task Scheduler chỉ khả dụng trên máy Windows cục bộ (trên Render bạn có thể bấm "Cập nhật tất cả" hoặc dùng Render Cron Job).</span>`;
      return;
    }
    scheduleBar.innerHTML = `
      <div class="stack-row-head">
        <div>
          <strong>Tự động chạy mỗi ngày:</strong>
          <span class="muted">${st.enabled ? `Đang bật lúc ${escapeHtml(st.time)}` : "Đang tắt"}</span>
        </div>
        <div style="display:flex;align-items:center;gap:6px">
          <input id="schedTimeInput" type="time" value="${escapeHtml(st.time || "08:00")}" style="padding:4px 8px;border-radius:8px;border:1px solid var(--border);background:var(--surface);color:var(--text)" />
          <button id="saveSchedBtn" type="button" class="action-pill">${st.enabled ? "Đổi giờ" : "Bật lịch"}</button>
          ${st.enabled ? `<button id="delSchedBtn" type="button" class="btn-danger-ghost" style="padding:5px 10px;font-size:12px">Tắt</button>` : ""}
        </div>
      </div>
    `;
    $("saveSchedBtn").addEventListener("click", async () => {
      const t = $("schedTimeInput").value || "08:00";
      const r = await fetch("/api/schedule", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ time: t }),
      });
      if (!r.ok) {
        const d = await r.json();
        showToast(d.error || "Không tạo được lịch", "alert-circle");
      } else {
        showToast(`Đã bật lịch chạy lúc ${t} hàng ngày`, "clock-3");
      }
      await renderScheduleBar();
    });
    const delBtn = $("delSchedBtn");
    if (delBtn) {
      delBtn.addEventListener("click", async () => {
        await fetch("/api/schedule", { method: "DELETE" });
        showToast("Đã tắt lịch chạy tự động");
        await renderScheduleBar();
      });
    }
  } catch (_) {}
}

async function renderWatchlist() {
  watchlistItems.innerHTML = `<p class="muted">Đang tải...</p>`;
  const res = await fetch("/api/watchlist");
  const data = await res.json();
  const items = data.items || [];
  runAllWatchlistBtn.classList.toggle("hidden", items.length === 0);
  if (!items.length) {
    watchlistItems.innerHTML = `<p class="muted">Chưa có chủ đề nào được theo dõi.</p>`;
    return;
  }
  watchlistItems.innerHTML = items
    .map((item) => {
      const lastRun = item.last_run_at ? new Date(item.last_run_at * 1000).toLocaleString("vi-VN") : "Chưa chạy";
      const countText = item.last_count !== null && item.last_count !== undefined ? ` • ${item.last_count} kết quả` : "";
      return `
        <div class="stack-row">
          <div class="stack-row-head">
            <div>
              <strong>${escapeHtml(item.topic)}</strong>
              <div class="muted">Lần cuối: ${escapeHtml(lastRun)}${escapeHtml(countText)}</div>
            </div>
            <div style="display:flex;gap:6px">
              <button type="button" class="btn-primary btn-sm" data-run-watch="${escapeHtml(item.topic)}">Chạy</button>
              <button type="button" class="btn-danger-ghost" data-del-watch="${escapeHtml(item.id)}">Xóa</button>
            </div>
          </div>
        </div>
      `;
    })
    .join("");

  watchlistItems.querySelectorAll("[data-run-watch]").forEach((btn) => {
    btn.addEventListener("click", () => {
      watchlistModal.classList.add("hidden");
      startResearch(btn.dataset.runWatch);
    });
  });
  watchlistItems.querySelectorAll("[data-del-watch]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await fetch(`/api/watchlist/${btn.dataset.delWatch}`, { method: "DELETE" });
      await renderWatchlist();
    });
  });
}

runAllWatchlistBtn.addEventListener("click", async () => {
  watchlistModal.classList.add("hidden");
  await launchJob("/api/watchlist/run-all", {}, "Đang cập nhật toàn bộ Watchlist...");
});

watchlistAddBtn.addEventListener("click", async () => {
  const topic = watchlistAddInput.value.trim();
  if (!topic) return;
  await fetch("/api/watchlist", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic, depth: currentDepth }),
  });
  watchlistAddInput.value = "";
  showToast(`Đã thêm "${topic}" vào Watchlist`);
  await renderWatchlist();
});

watchlistBtn.addEventListener("click", openWatchlistModal);
closeWatchlistBtn.addEventListener("click", () => watchlistModal.classList.add("hidden"));
watchlistBackdrop.addEventListener("click", () => watchlistModal.classList.add("hidden"));

// Content Studio
document.querySelectorAll("[data-studio-fmt]").forEach((btn) => {
  btn.addEventListener("click", async () => {
    if (!currentJob) return;
    document.querySelectorAll("[data-studio-fmt]").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    studioOutputWrap.classList.remove("hidden");
    studioTextarea.value = "Đang soạn nội dung từ dữ liệu 30 ngày qua...";
    studioProvider.textContent = "";
    try {
      const res = await fetch("/api/content-studio", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          format: btn.dataset.studioFmt,
          tone: studioToneInput.value.trim(),
          job_id: currentJob.id || "",
          job_payload: currentJob,
        }),
      });
      const data = await res.json();
      studioTextarea.value = data.text || data.error || "";
      studioProvider.textContent = data.provider || "";
    } catch (err) {
      studioTextarea.value = `Lỗi tạo nội dung: ${err.message}`;
    }
  });
});

copyStudioBtn.addEventListener("click", async () => {
  if (!studioTextarea.value.trim()) return;
  await navigator.clipboard.writeText(studioTextarea.value);
  showToast("Đã sao chép nội dung vào clipboard");
});

// Bookmarks
function updateBookmarkBadge() {
  bmCountBadge.textContent = String(allBookmarksCache.length);
  bmCountBadge.classList.toggle("hidden", allBookmarksCache.length === 0);
}

async function loadBookmarksState() {
  try {
    const res = await fetch("/api/bookmarks");
    const data = await res.json();
    allBookmarksCache = data.items || [];
    savedBookmarkUrls = new Set(allBookmarksCache.map((x) => x.url));
    updateBookmarkBadge();
  } catch (_) {}
}

document.addEventListener("click", async (e) => {
  const btn = e.target.closest(".bookmark-btn");
  if (!btn) return;
  const payload = {
    url: btn.dataset.bmUrl,
    title: btn.dataset.bmTitle,
    source: btn.dataset.bmSource,
    summary: btn.dataset.bmSummary,
    topic: currentJob ? currentJob.topic : "",
  };
  btn.disabled = true;
  try {
    const res = await fetch("/api/bookmarks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    allBookmarksCache = data.items || [];
    savedBookmarkUrls = new Set(allBookmarksCache.map((x) => x.url));
    updateBookmarkBadge();
    const isNowSaved = Boolean(data.saved);
    document.querySelectorAll(`.bookmark-btn[data-bm-url="${CSS.escape(payload.url)}"]`).forEach((el) => {
      el.classList.toggle("saved", isNowSaved);
      el.innerHTML = `<i data-lucide="${isNowSaved ? "bookmark-check" : "bookmark"}"></i><span>${isNowSaved ? "Đã lưu" : "Lưu"}</span>`;
    });
    refreshIcons();
    showToast(isNowSaved ? "Đã lưu vào tủ bài hay" : "Đã bỏ lưu bài viết", "bookmark");
  } finally {
    btn.disabled = false;
  }
});

function renderBookmarksModalList() {
  const q = bookmarkSearchInput.value.trim().toLowerCase();
  const list = q
    ? allBookmarksCache.filter((x) => `${x.title} ${x.summary} ${x.topic} ${x.source}`.toLowerCase().includes(q))
    : allBookmarksCache;
  if (!list.length) {
    bookmarksList.innerHTML = `<p class="muted">Chưa có bài viết nào được lưu. Bấm "Lưu" trên bất kỳ thẻ nguồn nào để cất vào tủ.</p>`;
    return;
  }
  bookmarksList.innerHTML = list
    .map((item) => {
      const info = sourceInfo(item.source);
      return `
        <div class="stack-row">
          <div class="stack-row-head">
            <span class="source-badge source-${escapeHtml(item.source)}">${escapeHtml(info.label)}</span>
            <span class="muted">${escapeHtml(item.topic || "")}</span>
          </div>
          <a class="open-link" style="font-size:14px" href="${escapeHtml(item.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(item.title)}<i data-lucide="arrow-up-right"></i></a>
          ${item.summary ? `<p class="muted">${escapeHtml(item.summary)}</p>` : ""}
          <div style="display:flex;justify-content:flex-end">
            <button type="button" class="btn-danger-ghost" style="padding:4px 10px;font-size:12px" data-del-bm="${escapeHtml(item.id)}">Xóa</button>
          </div>
        </div>
      `;
    })
    .join("");
  bookmarksList.querySelectorAll("[data-del-bm]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const r = await fetch(`/api/bookmarks/${btn.dataset.delBm}`, { method: "DELETE" });
      const d = await r.json();
      allBookmarksCache = d.items || [];
      savedBookmarkUrls = new Set(allBookmarksCache.map((x) => x.url));
      updateBookmarkBadge();
      renderBookmarksModalList();
    });
  });
  refreshIcons();
}

bookmarksBtn.addEventListener("click", async () => {
  bookmarksModal.classList.remove("hidden");
  bookmarkSearchInput.value = "";
  await loadBookmarksState();
  renderBookmarksModalList();
});
bookmarkSearchInput.addEventListener("input", renderBookmarksModalList);
closeBookmarksBtn.addEventListener("click", () => bookmarksModal.classList.add("hidden"));
bookmarksBackdrop.addEventListener("click", () => bookmarksModal.classList.add("hidden"));
copyBookmarksBtn.addEventListener("click", async () => {
  if (!allBookmarksCache.length) return;
  const text = allBookmarksCache.map((b) => `- [${b.source}] ${b.title}: ${b.url}`).join("\n");
  await navigator.clipboard.writeText(text);
  showToast("Đã sao chép tất cả link đã lưu");
});

function bootApp() {
  applyTheme(localStorage.getItem("l30d_theme") || "light");
  refreshIcons();
  loadHealth();
  loadSettings();
  loadBookmarksState();
  loadHomeRecent();
}

if (document.readyState === "loading") {
  window.addEventListener("DOMContentLoaded", bootApp);
} else {
  bootApp();
}
