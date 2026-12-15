(() => {
  const GROUP_ORDER = ["cell", "protein", "probe", "cas"];
  const STORAGE_KEY = "yaolab_workbench_state_v1";

  const state = {
    mode: "checking", // "local" | "static"
    payload: null,
    latestPayload: null,
    archiveIndex: null,
    archiveCache: {},
    activePeriod: "latest", // "latest" | "YYYY-MM"
    searchAllHistory: false,
    allHistoryPool: null, // { cell: [], protein: [], probe: [], cas: [] }
    userState: {
      starred: {},
      read: {},
      notes: {},
      starred_snapshots: {},
    },
    searchQuery: "",
    globalFilter: "all", // all | top | preprint | cross | starred | unread
    sortMode: "journal", // journal | score | date
    subtopicFilter: { cell: "", protein: "", probe: "", cas: "" },
    viewMode: "quad", // quad | focus
    focusedGroup: "cell",
    selectedPaperId: null,
  };

  const els = {
    modeBadge: document.getElementById("modeBadge"),
    metaSummary: document.getElementById("metaSummary"),
    searchInput: document.getElementById("searchInput"),
    clearSearchBtn: document.getElementById("clearSearchBtn"),
    searchAllHistoryToggle: document.getElementById("searchAllHistoryToggle"),
    viewToggleBtn: document.getElementById("viewToggleBtn"),
    viewToggleLabel: document.getElementById("viewToggleLabel"),
    profilesBtn: document.getElementById("profilesBtn"),
    exportMdBtn: document.getElementById("exportMdBtn"),
    fetchModalBtn: document.getElementById("fetchModalBtn"),
    globalFilterChips: document.getElementById("globalFilterChips"),
    groupFocusTabs: document.getElementById("groupFocusTabs"),
    periodSelect: document.getElementById("periodSelect"),
    sortSelect: document.getElementById("sortSelect"),
    filterStats: document.getElementById("filterStats"),
    starredCount: document.getElementById("starredCount"),
    workbenchGrid: document.getElementById("workbenchGrid"),
    drawerBackdrop: document.getElementById("drawerBackdrop"),
    detailDrawer: document.getElementById("detailDrawer"),
    closeDrawerBtn: document.getElementById("closeDrawerBtn"),
    drawerMetaBadges: document.getElementById("drawerMetaBadges"),
    drawerBody: document.getElementById("drawerBody"),
    profilesModal: document.getElementById("profilesModal"),
    profilesModalBody: document.getElementById("profilesModalBody"),
    fetchModal: document.getElementById("fetchModal"),
    fetchStaticNotice: document.getElementById("fetchStaticNotice"),
    fetchForm: document.getElementById("fetchForm"),
    fetchStartDate: document.getElementById("fetchStartDate"),
    fetchEndDate: document.getElementById("fetchEndDate"),
    fetchStatusBox: document.getElementById("fetchStatusBox"),
    fetchSubmitBtn: document.getElementById("fetchSubmitBtn"),
    exportModal: document.getElementById("exportModal"),
    exportScopeSelect: document.getElementById("exportScopeSelect"),
    exportTextarea: document.getElementById("exportTextarea"),
    copyExportBtn: document.getElementById("copyExportBtn"),
    downloadExportBtn: document.getElementById("downloadExportBtn"),
    toast: document.getElementById("toast"),
  };

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function showToast(msg) {
    els.toast.textContent = msg;
    els.toast.classList.remove("hidden");
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => {
      els.toast.classList.add("hidden");
    }, 2400);
  }

  function loadLocalStorageState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return;
      const parsed = JSON.parse(raw);
      state.userState = {
        starred: parsed.starred || {},
        read: parsed.read || {},
        notes: parsed.notes || {},
        starred_snapshots: parsed.starred_snapshots || {},
      };
    } catch {
      // Ignore corrupt localStorage
    }
  }

  async function persistUserState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state.userState));
    } catch {
      // Ignore storage quota errors
    }
    if (state.mode === "local") {
      try {
        await fetch("/api/state", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(state.userState),
        });
      } catch {
        // Keep localStorage copy even if server write fails
      }
    }
  }

  async function detectModeAndLoadData() {
    let localDetected = false;
    if (window.location.protocol !== "file:") {
      try {
        const healthRes = await fetch("/api/health", { cache: "no-store" });
        if (healthRes.ok) {
          const health = await healthRes.json();
          if (health && health.mode === "local") {
            localDetected = true;
          }
        }
      } catch {
        localDetected = false;
      }
    }

    if (localDetected) {
      state.mode = "local";
      const res = await fetch("/api/data", { cache: "no-store" });
      const data = await res.json();
      state.latestPayload = data.papers;
      state.payload = data.papers;
      state.archiveIndex = data.archive_index || null;
      if (data.user_state) {
        state.userState = {
          starred: data.user_state.starred || {},
          read: data.user_state.read || {},
          notes: data.user_state.notes || {},
          starred_snapshots: data.user_state.starred_snapshots || {},
        };
      }
    } else {
      state.mode = "static";
      loadLocalStorageState();
      try {
        const res = await fetch("data/papers.json", { cache: "no-store" });
        if (res.ok) {
          state.payload = await res.json();
        } else if (window.__YAOLAB_PAPERS__) {
          state.payload = window.__YAOLAB_PAPERS__;
        }
      } catch {
        if (window.__YAOLAB_PAPERS__) {
          state.payload = window.__YAOLAB_PAPERS__;
        }
      }
      state.latestPayload = state.payload;
      try {
        const idxRes = await fetch("data/archive_index.json", { cache: "no-store" });
        if (idxRes.ok) {
          state.archiveIndex = await idxRes.json();
        } else if (window.__YAOLAB_ARCHIVE_INDEX__) {
          state.archiveIndex = window.__YAOLAB_ARCHIVE_INDEX__;
        }
      } catch {
        if (window.__YAOLAB_ARCHIVE_INDEX__) {
          state.archiveIndex = window.__YAOLAB_ARCHIVE_INDEX__;
        }
      }
    }

    populatePeriodSelect();
    updateModeBadge();
    renderAll();
  }

  function populatePeriodSelect() {
    if (!els.periodSelect) return;
    const prev = state.activePeriod || "latest";
    const opts = ['<option value="latest">最新一周 (默认)</option>'];
    const months = (state.archiveIndex && state.archiveIndex.months) || [];
    for (const m of months) {
      opts.push(
        `<option value="${escapeHtml(m.month)}">${escapeHtml(m.label)} (${m.total}篇)</option>`
      );
    }
    els.periodSelect.innerHTML = opts.join("");
    if (prev === "latest" || months.some((m) => m.month === prev)) {
      els.periodSelect.value = prev;
    } else {
      state.activePeriod = "latest";
      els.periodSelect.value = "latest";
    }
  }

  async function fetchArchiveMonth(month) {
    if (state.archiveCache[month]) return state.archiveCache[month];
    const url = state.mode === "local" ? `/data/archive/${month}.json` : `data/archive/${month}.json`;
    const res = await fetch(url, { cache: "no-store" });
    if (!res.ok) throw new Error(`无法加载归档 ${month}`);
    const data = await res.json();
    state.archiveCache[month] = data;
    return data;
  }

  async function ensureAllHistoryPool() {
    if (state.allHistoryPool) return state.allHistoryPool;
    const months = (state.archiveIndex && state.archiveIndex.months) || [];
    const loaded = await Promise.all(
      months.map((m) => fetchArchiveMonth(m.month).catch(() => null))
    );
    const pool = { cell: [], protein: [], probe: [], cas: [] };
    const seen = { cell: new Set(), protein: new Set(), probe: new Set(), cas: new Set() };

    const sources = [state.latestPayload, ...loaded].filter(Boolean);
    for (const src of sources) {
      for (const gid of GROUP_ORDER) {
        for (const p of (src.papers && src.papers[gid]) || []) {
          if (!p || !p.id || seen[gid].has(p.id)) continue;
          seen[gid].add(p.id);
          pool[gid].push(p);
        }
      }
    }
    state.allHistoryPool = pool;
    return pool;
  }

  async function switchPeriod(periodVal) {
    state.activePeriod = periodVal;
    if (periodVal === "latest") {
      state.payload = state.latestPayload;
      renderAll();
      return;
    }
    try {
      const archData = await fetchArchiveMonth(periodVal);
      state.payload = archData;
      renderAll();
    } catch (err) {
      showToast(err.message || "加载月度归档失败");
      state.activePeriod = "latest";
      if (els.periodSelect) els.periodSelect.value = "latest";
    }
  }

  function updateModeBadge() {
    if (state.mode === "local") {
      els.modeBadge.textContent = "本地工作台模式";
      els.modeBadge.className = "mode-badge mode-local";
      els.fetchModalBtn.textContent = "立即抓取更新";
    } else {
      els.modeBadge.textContent = "GitHub Pages 静态模式";
      els.modeBadge.className = "mode-badge mode-static";
      els.fetchModalBtn.textContent = "更新方式 / 抓新";
    }
  }

  function getPaperById(paperId) {
    const pools = [];
    if (state.payload && state.payload.papers) pools.push(state.payload.papers);
    if (state.allHistoryPool) pools.push(state.allHistoryPool);
    if (state.latestPayload && state.latestPayload.papers) pools.push(state.latestPayload.papers);
    for (const arch of Object.values(state.archiveCache)) {
      if (arch && arch.papers) pools.push(arch.papers);
    }
    for (const pool of pools) {
      for (const gid of GROUP_ORDER) {
        const found = (pool[gid] || []).find((p) => p.id === paperId);
        if (found) return found;
      }
    }
    if (state.userState.starred_snapshots && state.userState.starred_snapshots[paperId]) {
      return state.userState.starred_snapshots[paperId];
    }
    return null;
  }

  function matchesGlobalFilter(paper) {
    const id = paper.id;
    const isStarred = Boolean(state.userState.starred[id]);
    const isRead = Boolean(state.userState.read[id]);

    if (state.globalFilter === "top") {
      if (paper.journal_tier !== "S" && paper.journal_tier !== "A") return false;
    } else if (state.globalFilter === "preprint") {
      if (paper.journal_tier !== "preprint") return false;
    } else if (state.globalFilter === "cross") {
      if (!paper.cross_groups || paper.cross_groups.length === 0) return false;
    } else if (state.globalFilter === "starred") {
      if (!isStarred) return false;
    } else if (state.globalFilter === "unread") {
      if (isRead) return false;
    }

    const q = state.searchQuery.trim().toLowerCase();
    if (q) {
      const zs = paper.zh_summary || {};
      const ts = paper.tracked_scholar || {};
      const hay = [
        paper.title,
        paper.abstract,
        paper.journal,
        (paper.authors || []).join(" "),
        (paper.matched_keywords || []).join(" "),
        (paper.zh_subtopics || []).join(" "),
        paper.zh_reason,
        zs.what,
        zs.innovation,
        zs.help,
        ts.name_zh,
        ts.name_en,
        ts.institution,
        ts.line,
      ]
        .join(" ")
        .toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  }

  function paperJournalPriority(paper) {
    if (typeof paper.journal_priority === "number") return paper.journal_priority;
    return { S: 4, A: 3, preprint: 2, standard: 1 }[paper.journal_tier] || 1;
  }

  function effectiveSortPriority(paper) {
    const base = paperJournalPriority(paper);
    if (paper.tracked_scholar) {
      return base >= 4 ? 4.5 : Math.max(base, 3.5);
    }
    if (paper.rna_probe_focus) {
      if (base >= 4) return 4.3;
      if (base >= 3) return 3.3;
      if (base >= 2) return 2.5;
      return 1.5;
    }
    return base;
  }

  function getSourcePoolForGroup(gid) {
    const useHistory = state.searchAllHistory && state.searchQuery.trim() && state.allHistoryPool;
    let baseList = useHistory
      ? (state.allHistoryPool[gid] || [])
      : ((state.payload && state.payload.papers && state.payload.papers[gid]) || []);

    if (state.globalFilter === "starred" && state.userState.starred_snapshots) {
      const seenIds = new Set(baseList.map((p) => p.id));
      const extras = Object.entries(state.userState.starred_snapshots)
        .filter(([pid, snap]) => state.userState.starred[pid] && snap && snap.primary_group === gid && !seenIds.has(pid))
        .map(([, snap]) => snap);
      if (extras.length) {
        baseList = [...baseList, ...extras];
      }
    }
    return baseList;
  }

  function getFilteredPapersForGroup(gid) {
    if (!state.payload || !state.payload.papers) return [];
    const list = getSourcePoolForGroup(gid);
    const subFilter = state.subtopicFilter[gid];
    const filtered = list.filter((p) => {
      if (!matchesGlobalFilter(p)) return false;
      if (subFilter && !(p.zh_subtopics || []).includes(subFilter)) return false;
      return true;
    });
    return filtered.sort((a, b) => {
      if (state.sortMode === "date") {
        const dtCmp = String(b.pub_date || "").localeCompare(String(a.pub_date || ""));
        if (dtCmp !== 0) return dtCmp;
        return (b.total_score || 0) - (a.total_score || 0);
      }
      if (state.sortMode === "score") {
        const scCmp = (b.total_score || 0) - (a.total_score || 0);
        if (scCmp !== 0) return scCmp;
        return effectiveSortPriority(b) - effectiveSortPriority(a);
      }
      // Default "journal": priority journals first (CNS/JACS/Angew -> ACS/Polymer/Top -> Preprint -> Standard)
      const pDiff = effectiveSortPriority(b) - effectiveSortPriority(a);
      if (pDiff !== 0) return pDiff;
      const scDiff = (b.total_score || 0) - (a.total_score || 0);
      if (scDiff !== 0) return scDiff;
      return String(b.pub_date || "").localeCompare(String(a.pub_date || ""));
    });
  }

  function renderHeaderMeta() {
    if (!state.payload || !state.payload.meta) {
      els.metaSummary.textContent = "暂未加载文献数据，请运行抓取脚本";
      return;
    }
    const m = state.payload.meta;
    const archTotal = state.archiveIndex && state.archiveIndex.total_archived
      ? ` · 永久归档累计 ${state.archiveIndex.total_archived} 篇`
      : "";
    if (state.activePeriod !== "latest" && m.archive_month) {
      els.metaSummary.textContent =
        `${m.title || m.archive_month}（共 ${m.total_selected} 篇，累计覆盖 ${m.window_start || ""} ~ ${m.window_end || ""}） · 更新于 ${m.updated_at}${archTotal}`;
    } else if (m.incremental_only) {
      els.metaSummary.textContent =
        `本期全新 ${m.window_start} ~ ${m.window_end} · 去重历史后新增 ${m.total_selected} 篇 · 更新于 ${m.updated_at}${archTotal}`;
    } else {
      els.metaSummary.textContent =
        `最新一周 ${m.window_start} ~ ${m.window_end} · 已筛选 ${m.total_selected} 篇（去重候选 ${m.total_unique || m.total_selected} 篇） · 更新于 ${m.updated_at}${archTotal}`;
    }

    const starredTotal = Object.values(state.userState.starred).filter(Boolean).length;
    els.starredCount.textContent = String(starredTotal);
  }

  function renderQuadrants() {
    if (!state.payload) {
      els.workbenchGrid.innerHTML =
        '<div class="empty-state">未能加载文献数据（请检查 data/papers.json 或运行 scripts/fetcher.py）</div>';
      return;
    }

    const isFocus = state.viewMode === "focus";
    els.workbenchGrid.classList.toggle("single-focus", isFocus);
    els.groupFocusTabs.classList.toggle("hidden", !isFocus);
    els.viewToggleLabel.textContent = isFocus ? "返回四象限" : "单组专注视图";

    const groupsToRender = isFocus ? [state.focusedGroup] : GROUP_ORDER;
    let totalVisible = 0;

    const html = groupsToRender
      .map((gid) => {
        const cfg = state.payload.subgroups[gid];
        const allInGroup = getSourcePoolForGroup(gid);
        const visible = getFilteredPapersForGroup(gid);
        totalVisible += visible.length;

        const topCount = allInGroup.filter(
          (p) => p.journal_tier === "S" || p.journal_tier === "A"
        ).length;

        // Collect unique subtopic tags present in this group
        const subtopicCounts = {};
        for (const p of allInGroup) {
          for (const st of p.zh_subtopics || []) {
            subtopicCounts[st] = (subtopicCounts[st] || 0) + 1;
          }
        }
        const activeSub = state.subtopicFilter[gid] || "";
        const subPillsHtml = Object.entries(subtopicCounts)
          .map(([label, cnt]) => {
            const activeCls = activeSub === label ? "active" : "";
            return `<button class="subtopic-pill ${activeCls}" data-sub-group="${gid}" data-sub-label="${escapeHtml(label)}">${escapeHtml(label)} (${cnt})</button>`;
          })
          .join("");

        const cardsHtml = visible.length
          ? visible.map((p) => renderPaperCard(p, gid)).join("")
          : '<div class="empty-state">当前筛选条件下该组暂无匹配文献</div>';

        return `
          <section class="quadrant" style="--q-accent:${cfg.accent}; --q-soft:${cfg.accent_soft};">
            <div class="quadrant-header">
              <div class="quadrant-title-row">
                <div class="quadrant-title-left">
                  <span class="quadrant-dot"></span>
                  <h2 class="quadrant-name">${escapeHtml(cfg.full_name)}</h2>
                  <span class="pi-badge">负责老师：${escapeHtml(cfg.pi)}</span>
                </div>
                <div class="quadrant-counts">
                  <span class="count-pill">${visible.length} / ${allInGroup.length} 篇</span>
                  <span title="CNS及权威期刊数量">顶刊 ${topCount}</span>
                  <button class="expand-btn" data-focus-group="${gid}">
                    ${isFocus ? "四象限" : "放大"}
                  </button>
                </div>
              </div>
              <p class="quadrant-tagline">${escapeHtml(cfg.tagline)}</p>
              <div class="subtopic-pills">
                <button class="subtopic-pill ${activeSub === "" ? "active" : ""}" data-sub-group="${gid}" data-sub-label="">全部方向</button>
                ${subPillsHtml}
              </div>
            </div>
            <div class="quadrant-list">${cardsHtml}</div>
          </section>
        `;
      })
      .join("");

    els.workbenchGrid.innerHTML = html;
    if (state.searchAllHistory && state.searchQuery.trim() && state.allHistoryPool) {
      const mCnt = (state.archiveIndex && state.archiveIndex.months && state.archiveIndex.months.length) || 1;
      els.filterStats.textContent = `跨月历史检索（覆盖 ${mCnt} 个归档月）：命中 ${totalVisible} 篇`;
    } else {
      els.filterStats.textContent = `当前视图显示 ${totalVisible} 篇文献`;
    }
  }

  function renderSummaryBlock(paper) {
    const zs = paper.zh_summary;
    if (zs && (zs.what || zs.innovation || zs.help)) {
      const charCount = (zs.what || "").length + (zs.innovation || "").length + (zs.help || "").length;
      const srcLabel = zs.source === "ai" ? "AI深度解读" : "规则摘要";
      return `
        <div class="summary-box">
          <div class="summary-row">
            <span class="summary-label summary-label-what">做了什么</span>
            <span class="summary-text">${escapeHtml(zs.what || "")}</span>
          </div>
          <div class="summary-row">
            <span class="summary-label summary-label-innov">创新点</span>
            <span class="summary-text">${escapeHtml(zs.innovation || "")}</span>
          </div>
          <div class="summary-row">
            <span class="summary-label summary-label-help">课题帮助</span>
            <span class="summary-text">${escapeHtml(zs.help || "")}</span>
          </div>
          <div class="summary-footer-meta">${srcLabel} · ${charCount}字</div>
        </div>
      `;
    }
    const snippet = paper.abstract
      ? escapeHtml(paper.abstract)
      : "（暂无摘要，点击查看详情或原文）";
    return `<div class="summary-box"><div class="summary-text">${snippet}</div></div>`;
  }

  function renderPaperCard(paper, gid) {
    const isStarred = Boolean(state.userState.starred[paper.id]);
    const isRead = Boolean(state.userState.read[paper.id]);
    const hasNote = Boolean((state.userState.notes[paper.id] || "").trim());
    const tierClass = `tier-${paper.journal_tier || "standard"}`;

    const crossBadges = (paper.cross_groups || [])
      .map((cg) => {
        const name = state.payload.subgroups[cg]?.name || cg;
        return `<span class="tag-cross">× ${escapeHtml(name)}</span>`;
      })
      .join("");

    const subTags = (paper.zh_subtopics || [])
      .slice(0, 2)
      .map((st) => `<span class="tag-subtopic">${escapeHtml(st)}</span>`)
      .join("");

    const ts = paper.tracked_scholar;
    const scholarBadge = ts
      ? `<span class="tag-scholar">学者追踪 · ${escapeHtml(ts.name_zh)}${ts.name_en && ts.name_en !== ts.name_zh ? "/" + escapeHtml(ts.name_en) : ""} (${escapeHtml(ts.line)}·${escapeHtml(ts.role)})</span>`
      : "";
    const rnaProbeBadge = paper.rna_probe_focus
      ? `<span class="tag-rna-probe">RNA成像/探针</span>`
      : "";

    return `
      <article class="paper-card ${isRead ? "is-read" : ""}" data-paper-id="${escapeHtml(paper.id)}">
        <div class="paper-top-meta">
          <div class="meta-badges">
            <span class="tier-badge ${tierClass}">${escapeHtml(paper.journal_tier_label || "期刊")}</span>
            <span class="journal-name">${escapeHtml(paper.journal)}</span>
            <span class="pub-date">${escapeHtml(paper.pub_date)}</span>
          </div>
          <span class="score-badge" title="领域匹配综合分">Score ${paper.total_score}</span>
        </div>
        <h3 class="paper-title">${escapeHtml(paper.title)}</h3>
        ${renderSummaryBlock(paper)}
        <div class="paper-footer">
          <div class="paper-tags">
            ${scholarBadge}
            ${rnaProbeBadge}
            ${subTags}
            ${crossBadges}
          </div>
          <div class="paper-actions">
            <button class="icon-btn ${isStarred ? "active-star" : ""}" data-action="star" data-id="${escapeHtml(paper.id)}" title="收藏为子刊分析候选">
              ${isStarred ? "★ 已收藏" : "☆ 收藏"}
            </button>
            <button class="icon-btn ${isRead ? "active-read" : ""}" data-action="read" data-id="${escapeHtml(paper.id)}" title="标记已读">
              ${isRead ? "✓ 已读" : "已读"}
            </button>
            ${hasNote ? '<span class="tag-subtopic">📝 有笔记</span>' : ""}
          </div>
        </div>
      </article>
    `;
  }

  function highlightKeywords(text, keywords) {
    let safe = escapeHtml(text || "");
    if (!keywords || !keywords.length) return safe;
    const sorted = [...keywords].sort((a, b) => b.length - a.length);
    for (const kw of sorted) {
      if (!kw || kw.length < 3) continue;
      const escapedKw = kw.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      const re = new RegExp(`(${escapedKw})`, "gi");
      safe = safe.replace(re, '<mark class="kw-highlight">$1</mark>');
    }
    return safe;
  }

  function openDrawer(paperId) {
    const paper = getPaperById(paperId);
    if (!paper) return;
    state.selectedPaperId = paperId;

    const cfg = state.payload.subgroups[paper.primary_group];
    const isStarred = Boolean(state.userState.starred[paper.id]);
    const isRead = Boolean(state.userState.read[paper.id]);
    const noteText = state.userState.notes[paper.id] || "";

    const ts = paper.tracked_scholar;
    const scholarHeaderBadge = ts
      ? `<span class="tag-scholar">学者追踪 · ${escapeHtml(ts.name_zh)} (${escapeHtml(ts.line)}·${escapeHtml(ts.role)})</span>`
      : "";
    const rnaHeaderBadge = paper.rna_probe_focus
      ? `<span class="tag-rna-probe">RNA成像/探针</span>`
      : "";

    els.drawerMetaBadges.innerHTML = `
      <span class="tier-badge tier-${paper.journal_tier || "standard"}">${escapeHtml(paper.journal_tier_label)}</span>
      <span class="pi-badge" style="color:${cfg.accent}">${escapeHtml(cfg.name)}</span>
      ${scholarHeaderBadge}
      ${rnaHeaderBadge}
      <span class="pub-date">${escapeHtml(paper.pub_date)}</span>
    `;

    const maxScore = Math.max(10, ...Object.values(paper.scores || { a: 10 }));
    const scoreBarsHtml = GROUP_ORDER.map((gid) => {
      const g = state.payload.subgroups[gid];
      const sc = (paper.scores && paper.scores[gid]) || 0;
      const pct = Math.max(0, Math.min(100, Math.round((sc / maxScore) * 100)));
      return `
        <div class="score-bar-row">
          <span>${escapeHtml(g.name)}</span>
          <div class="score-bar-track">
            <div class="score-bar-fill" style="width:${pct}%; background:${g.accent};"></div>
          </div>
          <span>${sc}</span>
        </div>
      `;
    }).join("");

    const pdfLink = paper.pdf_url
      ? `<a class="btn btn-secondary" href="${escapeHtml(paper.pdf_url)}" target="_blank" rel="noopener">OA 全文 / PDF</a>`
      : "";
    const pmidLink = paper.pmid
      ? `<a class="btn btn-secondary" href="https://pubmed.ncbi.nlm.nih.gov/${escapeHtml(paper.pmid)}/" target="_blank" rel="noopener">PubMed</a>`
      : "";

    els.drawerBody.innerHTML = `
      <h2 class="drawer-title">${escapeHtml(paper.title)}</h2>
      <div class="drawer-authors">
        <strong>期刊：</strong>${escapeHtml(paper.journal)}
        ${paper.authors && paper.authors.length ? `<br/><strong>作者：</strong>${escapeHtml(paper.authors.join(", "))}` : ""}
        ${paper.doi ? `<br/><strong>DOI：</strong><code>${escapeHtml(paper.doi)}</code>` : ""}
      </div>
      <div class="drawer-links">
        <a class="btn btn-primary" href="${escapeHtml(paper.url)}" target="_blank" rel="noopener">打开原文链接</a>
        ${pdfLink}
        ${pmidLink}
        <button id="drawerStarBtn" class="btn ${isStarred ? "active-star" : "btn-secondary"}">${isStarred ? "★ 已加入子刊候选" : "☆ 收藏"}</button>
        <button id="drawerReadBtn" class="btn ${isRead ? "active-read" : "btn-secondary"}">${isRead ? "✓ 已读" : "标为已读"}</button>
      </div>

      <div class="drawer-section">
        <h3>中文深度精读（三段式总结）</h3>
        ${renderSummaryBlock(paper)}
        <div class="paper-tags" style="margin-top:8px;">
          ${(paper.zh_subtopics || []).map((t) => `<span class="tag-subtopic">${escapeHtml(t)}</span>`).join("")}
          ${(paper.matched_keywords || []).map((k) => `<span class="tag-subtopic">${escapeHtml(k)}</span>`).join("")}
        </div>
      </div>

      <div class="drawer-section">
        <h3>Abstract（关键词已高亮）</h3>
        <p class="drawer-abstract">${
          paper.abstract
            ? highlightKeywords(paper.abstract, paper.matched_keywords)
            : "暂无摘要，请点击上方“打开原文链接”查看出版商页面。"
        }</p>
      </div>

      <div class="drawer-section">
        <h3>四组相关性得分分布</h3>
        <div class="score-bars">${scoreBarsHtml}</div>
      </div>

      <div class="drawer-section">
        <h3>组会阅读笔记 & ima 同步</h3>
        <textarea id="drawerNoteInput" class="notes-editor" placeholder="记录机制亮点、实验方案启发或子刊汇报分工...">${escapeHtml(noteText)}</textarea>
        <div class="drawer-links" style="margin-top:8px;">
          <button id="saveNoteBtn" class="btn btn-primary">保存笔记</button>
          <button id="copyImaBtn" class="btn btn-secondary">复制为 ima 笔记格式</button>
        </div>
      </div>
    `;

    document.getElementById("drawerStarBtn").onclick = () => toggleStar(paper.id, true);
    document.getElementById("drawerReadBtn").onclick = () => toggleRead(paper.id, true);
    document.getElementById("saveNoteBtn").onclick = () => {
      const val = document.getElementById("drawerNoteInput").value;
      state.userState.notes[paper.id] = val;
      persistUserState();
      renderQuadrants();
      showToast(state.mode === "local" ? "笔记已保存至本地 data/user_state.json" : "笔记已保存至浏览器本地存储");
    };
    document.getElementById("copyImaBtn").onclick = () => {
      const note = document.getElementById("drawerNoteInput").value.trim();
      const md = formatPaperAsMarkdown(paper, note);
      copyText(md, "已复制为 ima 笔记 Markdown");
    };

    els.drawerBackdrop.classList.remove("hidden");
    els.detailDrawer.classList.remove("hidden");
    els.detailDrawer.setAttribute("aria-hidden", "false");
  }

  function closeDrawer() {
    state.selectedPaperId = null;
    els.drawerBackdrop.classList.add("hidden");
    els.detailDrawer.classList.add("hidden");
    els.detailDrawer.setAttribute("aria-hidden", "true");
  }

  function toggleStar(paperId, refreshDrawer = false) {
    const nextVal = !state.userState.starred[paperId];
    state.userState.starred[paperId] = nextVal;
    state.userState.starred_snapshots = state.userState.starred_snapshots || {};
    if (nextVal) {
      const snap = getPaperById(paperId);
      if (snap) {
        state.userState.starred_snapshots[paperId] = snap;
      }
    } else {
      delete state.userState.starred_snapshots[paperId];
    }
    persistUserState();
    renderAll();
    if (refreshDrawer && state.selectedPaperId === paperId) openDrawer(paperId);
  }

  function toggleRead(paperId, refreshDrawer = false) {
    state.userState.read[paperId] = !state.userState.read[paperId];
    persistUserState();
    renderAll();
    if (refreshDrawer && state.selectedPaperId === paperId) openDrawer(paperId);
  }

  function formatPaperAsMarkdown(paper, extraNote = "") {
    const cfg = state.payload.subgroups[paper.primary_group];
    const zs = paper.zh_summary || {};
    const ts = paper.tracked_scholar;
    const lines = [
      `### [${cfg.name}] ${paper.title}`,
      `- **期刊 / 日期**：${paper.journal}（${paper.pub_date} · ${paper.journal_tier_label}）`,
      `- **细分方向**：${(paper.zh_subtopics || []).join(" / ")}`,
    ];
    if (ts) {
      lines.push(`- **追踪学者**：${ts.name_zh}（${ts.institution} · ${ts.line} · ${ts.role}）`);
    }
    if (zs.what || zs.innovation || zs.help) {
      lines.push(`- **做了什么**：${zs.what || ""}`);
      lines.push(`- **创新点**：${zs.innovation || ""}`);
      lines.push(`- **课题帮助**：${zs.help || ""}`);
    } else {
      lines.push(`- **推荐理由**：${paper.zh_reason}`);
    }
    lines.push(`- **链接**：${paper.url}`);
    if (extraNote) {
      lines.push(`- **组会笔记**：${extraNote}`);
    }
    if (paper.abstract) {
      lines.push(`> **摘要**：${paper.abstract}`);
    }
    return lines.join("\n");
  }

  function buildExportMarkdown(scope) {
    if (!state.payload) return "";
    const m = state.payload.meta;
    const sections = [
      `# YAO LAB 文献周报与子刊分析候选`,
      `> 文献窗口：${m.window_start} ~ ${m.window_end} | 更新时间：${m.updated_at}`,
      "",
    ];

    for (const gid of GROUP_ORDER) {
      const cfg = state.payload.subgroups[gid];
      let pool = getSourcePoolForGroup(gid);
      if (scope === "starred") {
        const seen = new Set();
        const combined = [];
        for (const p of pool) {
          if (state.userState.starred[p.id] && !seen.has(p.id)) {
            seen.add(p.id);
            combined.push(p);
          }
        }
        for (const [pid, snap] of Object.entries(state.userState.starred_snapshots || {})) {
          if (state.userState.starred[pid] && snap && snap.primary_group === gid && !seen.has(pid)) {
            seen.add(pid);
            combined.push(snap);
          }
        }
        pool = combined;
      } else if (scope === "filtered") {
        pool = getFilteredPapersForGroup(gid).slice(0, 8);
      } else {
        pool = pool.slice(0, 5);
      }
      if (!pool.length) continue;

      sections.push(`## ${cfg.full_name}（负责老师：${cfg.pi}）`);
      sections.push("");
      for (const p of pool) {
        sections.push(formatPaperAsMarkdown(p, state.userState.notes[p.id] || ""));
        sections.push("");
      }
    }

    if (sections.length <= 3) {
      sections.push("（当前范围内暂无可导出文献，请先在卡片上点击 ☆ 收藏或切换导出范围。）");
    }
    return sections.join("\n");
  }

  function renderProfilesModal() {
    if (!state.payload || !state.payload.subgroups) return;
    const cards = GROUP_ORDER.map((gid) => {
      const g = state.payload.subgroups[gid];
      return `
        <div class="profile-card" style="--q-accent:${g.accent};">
          <h3>
            <span>${escapeHtml(g.full_name)}</span>
            <span class="pi-badge" style="color:${g.accent}">负责人：${escapeHtml(g.pi)}</span>
          </h3>
          <p>${escapeHtml(g.positioning)}</p>
          <ul>
            ${(g.sub_directions || []).map((d) => `<li>${escapeHtml(d)}</li>`).join("")}
          </ul>
          <div class="profile-tools">
            ${(g.core_tools || []).map((t) => `<span class="tag-subtopic">${escapeHtml(t)}</span>`).join("")}
          </div>
          <p style="margin-top:8px; font-size:11.5px; color:#64748b;">
            <strong>对标课题组：</strong>${escapeHtml((g.benchmark_labs || []).join(" · "))}
          </p>
        </div>
      `;
    }).join("");
    els.profilesModalBody.innerHTML = `<div class="profiles-grid">${cards}</div>`;
  }

  function openModal(id) {
    document.getElementById(id).classList.remove("hidden");
  }

  function closeModal(id) {
    document.getElementById(id).classList.add("hidden");
  }

  function copyText(text, successMsg) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(
        () => showToast(successMsg),
        () => fallbackCopy(text, successMsg)
      );
    } else {
      fallbackCopy(text, successMsg);
    }
  }

  function fallbackCopy(text, successMsg) {
    const ta = document.createElement("textarea");
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    document.body.removeChild(ta);
    showToast(successMsg);
  }

  function setFetchPresetDays(days) {
    const end = new Date();
    const start = new Date(end.getTime() - days * 86400000);
    els.fetchEndDate.value = end.toISOString().slice(0, 10);
    els.fetchStartDate.value = start.toISOString().slice(0, 10);
  }

  function renderAll() {
    renderHeaderMeta();
    renderQuadrants();
  }

  // Event wiring
  async function handleSearchChanged() {
    if (state.searchAllHistory && state.searchQuery.trim() && !state.allHistoryPool) {
      await ensureAllHistoryPool();
    }
    renderQuadrants();
  }

  els.searchInput.addEventListener("input", (e) => {
    state.searchQuery = e.target.value || "";
    els.clearSearchBtn.classList.toggle("hidden", !state.searchQuery);
    handleSearchChanged();
  });

  els.clearSearchBtn.addEventListener("click", () => {
    state.searchQuery = "";
    els.searchInput.value = "";
    els.clearSearchBtn.classList.add("hidden");
    renderQuadrants();
  });

  if (els.searchAllHistoryToggle) {
    els.searchAllHistoryToggle.addEventListener("change", (e) => {
      state.searchAllHistory = Boolean(e.target.checked);
      handleSearchChanged();
    });
  }

  if (els.periodSelect) {
    els.periodSelect.addEventListener("change", (e) => {
      switchPeriod(e.target.value || "latest");
    });
  }

  els.globalFilterChips.addEventListener("click", (e) => {
    const btn = e.target.closest(".chip");
    if (!btn) return;
    state.globalFilter = btn.dataset.filter;
    els.globalFilterChips.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    renderQuadrants();
  });

  els.groupFocusTabs.addEventListener("click", (e) => {
    const btn = e.target.closest(".focus-tab");
    if (!btn) return;
    state.focusedGroup = btn.dataset.group;
    els.groupFocusTabs.querySelectorAll(".focus-tab").forEach((t) => t.classList.remove("active"));
    btn.classList.add("active");
    renderQuadrants();
  });

  els.viewToggleBtn.addEventListener("click", () => {
    state.viewMode = state.viewMode === "quad" ? "focus" : "quad";
    renderQuadrants();
  });

  if (els.sortSelect) {
    els.sortSelect.addEventListener("change", (e) => {
      state.sortMode = e.target.value || "journal";
      renderQuadrants();
    });
  }

  els.workbenchGrid.addEventListener("click", (e) => {
    const subBtn = e.target.closest("[data-sub-group]");
    if (subBtn) {
      const g = subBtn.dataset.subGroup;
      state.subtopicFilter[g] = subBtn.dataset.subLabel;
      renderQuadrants();
      return;
    }

    const focusBtn = e.target.closest("[data-focus-group]");
    if (focusBtn) {
      const g = focusBtn.dataset.focusGroup;
      if (state.viewMode === "focus" && state.focusedGroup === g) {
        state.viewMode = "quad";
      } else {
        state.viewMode = "focus";
        state.focusedGroup = g;
        els.groupFocusTabs.querySelectorAll(".focus-tab").forEach((t) => {
          t.classList.toggle("active", t.dataset.group === g);
        });
      }
      renderQuadrants();
      return;
    }

    const actionBtn = e.target.closest("[data-action]");
    if (actionBtn) {
      e.stopPropagation();
      const id = actionBtn.dataset.id;
      if (actionBtn.dataset.action === "star") toggleStar(id);
      if (actionBtn.dataset.action === "read") toggleRead(id);
      return;
    }

    const card = e.target.closest(".paper-card");
    if (card) {
      openDrawer(card.dataset.paperId);
    }
  });

  els.closeDrawerBtn.addEventListener("click", closeDrawer);
  els.drawerBackdrop.addEventListener("click", closeDrawer);

  els.profilesBtn.addEventListener("click", () => {
    renderProfilesModal();
    openModal("profilesModal");
  });

  els.exportMdBtn.addEventListener("click", () => {
    const hasStarred = Object.values(state.userState.starred).some(Boolean);
    els.exportScopeSelect.value = hasStarred ? "starred" : "filtered";
    els.exportTextarea.value = buildExportMarkdown(els.exportScopeSelect.value);
    openModal("exportModal");
  });

  els.exportScopeSelect.addEventListener("change", () => {
    els.exportTextarea.value = buildExportMarkdown(els.exportScopeSelect.value);
  });

  els.copyExportBtn.addEventListener("click", () => {
    copyText(els.exportTextarea.value, "Markdown 已复制到剪贴板");
  });

  els.downloadExportBtn.addEventListener("click", () => {
    const blob = new Blob([els.exportTextarea.value], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `yaolab-literature-${new Date().toISOString().slice(0, 10)}.md`;
    a.click();
    URL.revokeObjectURL(url);
  });

  els.fetchModalBtn.addEventListener("click", () => {
    if (state.payload && state.payload.meta) {
      els.fetchStartDate.value = state.payload.meta.window_start;
      els.fetchEndDate.value = state.payload.meta.window_end;
    } else {
      setFetchPresetDays(7);
    }
    els.fetchStatusBox.classList.add("hidden");
    const isStatic = state.mode !== "local";
    els.fetchStaticNotice.classList.toggle("hidden", !isStatic);
    els.fetchSubmitBtn.disabled = isStatic;
    openModal("fetchModal");
  });

  document.querySelectorAll("[data-days]").forEach((btn) => {
    btn.addEventListener("click", () => setFetchPresetDays(Number(btn.dataset.days)));
  });

  els.fetchForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (state.mode !== "local") return;
    els.fetchSubmitBtn.disabled = true;
    els.fetchSubmitBtn.textContent = "抓取中（约15秒）...";
    els.fetchStatusBox.classList.remove("hidden");
    els.fetchStatusBox.textContent = "正在并行检索 PubMed 与 OpenAlex 最新文献并去重归类...";

    try {
      const res = await fetch("/api/fetch", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          start_date: els.fetchStartDate.value,
          end_date: els.fetchEndDate.value,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "抓取失败");
      state.latestPayload = data.papers;
      state.payload = data.papers;
      state.activePeriod = "latest";
      state.archiveCache = {};
      state.allHistoryPool = null;
      const idxRes = await fetch("/data/archive_index.json", { cache: "no-store" });
      if (idxRes.ok) {
        state.archiveIndex = await idxRes.json();
      }
      populatePeriodSelect();
      renderAll();
      const c = data.papers.meta.counts;
      els.fetchStatusBox.textContent =
        `抓取完成！细胞组 ${c.cell} 篇 · 蛋白组 ${c.protein} 篇 · 探针组 ${c.probe} 篇 · Cas组 ${c.cas} 篇`;
      showToast("四组文献已刷新");
    } catch (err) {
      els.fetchStatusBox.textContent = `抓取失败：${err.message}`;
    } finally {
      els.fetchSubmitBtn.disabled = false;
      els.fetchSubmitBtn.textContent = "开始抓取并刷新";
    }
  });

  document.querySelectorAll("[data-close-modal]").forEach((btn) => {
    btn.addEventListener("click", () => closeModal(btn.dataset.closeModal));
  });

  document.querySelectorAll(".modal-backdrop").forEach((backdrop) => {
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) backdrop.classList.add("hidden");
    });
  });

  detectModeAndLoadData();
})();
