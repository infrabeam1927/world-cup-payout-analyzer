(function () {
  "use strict";
  const D = window.WC_DATA;
  const fmtUSD = (n) => {
    if (n == null) return "—";
    const abs = Math.abs(n);
    if (abs >= 1e6) return "$" + (n / 1e6).toFixed(n % 1e6 === 0 ? 0 : 1) + "M";
    if (abs >= 1e3) return "$" + (n / 1e3).toFixed(0) + "K";
    return "$" + n;
  };
  const fmtPct = (n) => (n > 0 ? "+" : "") + n.toFixed(1) + "%";

  const tooltip = document.getElementById("tooltip");
  function showTooltip(evt, html) {
    tooltip.innerHTML = html;
    tooltip.classList.add("show");
    moveTooltip(evt);
  }
  function moveTooltip(evt) {
    const pad = 14;
    let x = evt.clientX + pad, y = evt.clientY + pad;
    const rect = tooltip.getBoundingClientRect();
    if (x + rect.width > window.innerWidth) x = evt.clientX - rect.width - pad;
    if (y + rect.height > window.innerHeight) y = evt.clientY - rect.height - pad;
    tooltip.style.left = x + "px";
    tooltip.style.top = y + "px";
  }
  function hideTooltip() { tooltip.classList.remove("show"); }

  // ---------------------------------------------------------------------
  // KPI row
  // ---------------------------------------------------------------------
  function renderKpis() {
    const h = D.headline;
    const officialGrowth = (h.officialPool2026 - h.officialPool2022) / h.officialPool2022 * 100;
    const champGrowth = (h.champion2026.total - h.champion2022.total) / h.champion2022.total * 100;
    const baseGrowth = (h.baseGuarantee2026 - h.baseGuarantee2022) / h.baseGuarantee2022 * 100;

    const tiles = [
      {
        label: "Official FIFA prize pool",
        value: fmtUSD(h.officialPool2022) + " → " + fmtUSD(h.officialPool2026),
        delta: fmtPct(officialGrowth), up: true,
        sub: h.teamCount2022 + " teams → " + h.teamCount2026 + " teams",
      },
      {
        label: "Champion's total payout",
        value: h.champion2022.flag + " " + fmtUSD(h.champion2022.total) + " → " + h.champion2026.flag + " " + fmtUSD(h.champion2026.total),
        delta: fmtPct(champGrowth), up: true,
        sub: h.champion2022.team + " (2022) vs " + h.champion2026.team + " (2026)",
      },
      {
        label: "Per-team base guarantee",
        value: fmtUSD(h.baseGuarantee2022) + " → " + fmtUSD(h.baseGuarantee2026),
        delta: fmtPct(baseGrowth), up: true,
        sub: "paid to every qualified nation, win or lose",
      },
      {
        label: "Actual computed total paid",
        value: fmtUSD(h.actualTotal2022) + " → " + fmtUSD(h.actualTotal2026),
        delta: fmtPct((h.actualTotal2026 - h.actualTotal2022) / h.actualTotal2022 * 100), up: true,
        sub: "summed from this dataset's real results",
      },
    ];

    document.getElementById("kpi-row").innerHTML = tiles.map(t => `
      <div class="kpi-tile">
        <div class="label">${t.label}</div>
        <div class="value">${t.value}</div>
        <div class="delta ${t.up ? "up" : "down"}">${t.delta}</div>
        <div class="sub">${t.sub}</div>
      </div>
    `).join("");
  }

  // ---------------------------------------------------------------------
  // Grouped bar chart: tier comparison (performance prize by stage)
  // ---------------------------------------------------------------------
  function renderTierComparison() {
    const rows = D.tierComparison;
    const max = Math.max(...rows.map(r => Math.max(r.prize2022 || 0, r.prize2026 || 0)));
    const scale = (v) => (v == null ? 0 : (v / max) * 100) + "%";

    const html = rows.map(r => `
      <div class="bar-group">
        <div class="bar-pair">
          ${r.prize2022 != null ? `
            <div class="bar y2022" style="height:${scale(r.prize2022)}"
                 data-tip="<b>${r.stage} · 2022</b>${fmtUSD(r.prize2022)} performance prize per team">
              <span class="val">${fmtUSD(r.prize2022)}</span>
            </div>` : `<div style="width:24px"></div>`}
          ${r.prize2026 != null ? `
            <div class="bar y2026" style="height:${scale(r.prize2026)}"
                 data-tip="<b>${r.stage} · 2026</b>${fmtUSD(r.prize2026)} performance prize per team">
              <span class="val">${fmtUSD(r.prize2026)}</span>
            </div>` : `<div style="width:24px"></div>`}
        </div>
        <div class="cat-label">${r.stage}</div>
        ${r.prize2022 == null ? `<div class="new-tag">New in 2026</div>` : ""}
      </div>
    `).join("");
    document.getElementById("tier-comparison-chart").innerHTML = html;
    wireBarTooltips(document.getElementById("tier-comparison-chart"));
  }

  // ---------------------------------------------------------------------
  // Grouped bar chart: total paid per tier (all teams summed)
  // ---------------------------------------------------------------------
  function renderTierTotals() {
    const rows = D.tierTotals;
    const max = Math.max(...rows.map(r => Math.max(r.total2022 || 0, r.total2026 || 0)));
    const scale = (v) => (v == null ? 0 : (v / max) * 100) + "%";

    const html = rows.map(r => `
      <div class="bar-group">
        <div class="bar-pair">
          ${r.total2022 != null ? `
            <div class="bar y2022" style="height:${scale(r.total2022)}"
                 data-tip="<b>${r.stage} · 2022</b>${fmtUSD(r.total2022)} total to ${r.teams2022} team${r.teams2022 === 1 ? "" : "s"}">
              <span class="val">${fmtUSD(r.total2022)}</span>
            </div>` : `<div style="width:24px"></div>`}
          ${r.total2026 != null ? `
            <div class="bar y2026" style="height:${scale(r.total2026)}"
                 data-tip="<b>${r.stage} · 2026</b>${fmtUSD(r.total2026)} total to ${r.teams2026} team${r.teams2026 === 1 ? "" : "s"}">
              <span class="val">${fmtUSD(r.total2026)}</span>
            </div>` : `<div style="width:24px"></div>`}
        </div>
        <div class="cat-label">${r.stage}</div>
        ${r.total2022 == null ? `<div class="new-tag">New in 2026</div>` : ""}
      </div>
    `).join("");
    document.getElementById("tier-totals-chart").innerHTML = html;
    wireBarTooltips(document.getElementById("tier-totals-chart"));
  }

  function wireBarTooltips(container) {
    container.querySelectorAll(".bar[data-tip]").forEach(bar => {
      bar.addEventListener("mousemove", (e) => showTooltip(e, bar.dataset.tip));
      bar.addEventListener("mouseleave", hideTooltip);
    });
  }

  // ---------------------------------------------------------------------
  // Dumbbell: teams present in both tournaments, total payout 2022 -> 2026
  // ---------------------------------------------------------------------
  function renderMovers() {
    const rows = D.overlap;
    const allVals = rows.flatMap(r => [r.total2022, r.total2026]);
    const min = Math.min(...allVals), max = Math.max(...allVals);
    const pos = (v) => 8 + ((v - min) / (max - min)) * 84 + "%";

    const html = rows.map(r => `
      <div class="dumbbell-row">
        <div class="who"><span class="flag">${r.flag}</span><span>${r.team}</span></div>
        <div class="dumbbell-track">
          <div class="line" style="left:${pos(Math.min(r.total2022, r.total2026))};width:calc(${pos(Math.max(r.total2022, r.total2026))} - ${pos(Math.min(r.total2022, r.total2026))})"></div>
          <div class="dot y2022" style="left:${pos(r.total2022)}"
               data-tip="<b>${r.team} · 2022</b>${r.stage2022} — ${fmtUSD(r.total2022)}"></div>
          <div class="dot y2026" style="left:${pos(r.total2026)}"
               data-tip="<b>${r.team} · 2026</b>${r.stage2026} — ${fmtUSD(r.total2026)}"></div>
        </div>
        <div class="delta ${r.delta >= 0 ? "up" : "down"}">${r.delta >= 0 ? "+" : ""}${fmtUSD(r.delta)} (${fmtPct(r.deltaPct)})</div>
      </div>
    `).join("");
    document.getElementById("movers-list").innerHTML = html;
    document.querySelectorAll("#movers-list .dot[data-tip]").forEach(dot => {
      dot.addEventListener("mousemove", (e) => showTooltip(e, dot.dataset.tip));
      dot.addEventListener("mouseleave", hideTooltip);
    });

    const gains = rows.filter(r => r.delta > 0).length;
    document.getElementById("movers-summary").textContent =
      `${gains} of ${rows.length} teams that competed in both tournaments earned more in 2026 than they did in 2022 — including several that exited at the exact same stage both times.`;
  }

  // ---------------------------------------------------------------------
  // Team explorer
  // ---------------------------------------------------------------------
  function renderExplorer() {
    const yearSel = document.getElementById("explorer-year");
    const teamSel = document.getElementById("explorer-team");

    function populateTeams() {
      const year = Number(yearSel.value);
      const teams = D.teams.filter(t => t.year === year).sort((a, b) => a.team.localeCompare(b.team));
      teamSel.innerHTML = teams.map(t => `<option value="${t.team}">${t.flag} ${t.team} — ${t.stage}</option>`).join("");
      renderCard(year, teamSel.value);
    }

    function renderCard(year, teamName) {
      const t = D.teams.find(x => x.year === year && x.team === teamName);
      if (!t) return;
      const yearClass = year === 2022 ? "y2022" : "y2026";
      document.getElementById("team-card").innerHTML = `
        <div class="team-card-head">
          <span class="flag">${t.flag}</span>
          <div>
            <h3>${t.team} <span style="color:var(--text-muted);font-weight:500;font-size:15px">· ${t.year}</span></h3>
            <span class="stage-pill ${yearClass}">${t.stage} · Group ${t.group}</span>
          </div>
        </div>
        <div class="team-kpis">
          <div class="tile"><div class="label">Total payout</div><div class="value">${fmtUSD(t.totalPayout)}</div></div>
          <div class="tile"><div class="label">Performance prize</div><div class="value">${fmtUSD(t.performancePrize)}</div></div>
          <div class="tile"><div class="label">Base guarantee</div><div class="value">${fmtUSD(t.baseGuarantee)}</div></div>
          <div class="tile"><div class="label">Record</div><div class="value">${t.wins}W–${t.draws}D–${t.losses}L</div></div>
        </div>
      `;
    }

    yearSel.addEventListener("change", populateTeams);
    teamSel.addEventListener("change", () => renderCard(Number(yearSel.value), teamSel.value));
    populateTeams();
  }

  // ---------------------------------------------------------------------
  // Leaderboards: top 10 earners per year, ranked horizontal bars
  // ---------------------------------------------------------------------
  function renderLeaderboards() {
    const overallMax = Math.max(...D.teams.map(t => t.totalPayout));

    function build(year, containerId) {
      const rows = D.teams
        .filter(t => t.year === year)
        .sort((a, b) => b.totalPayout - a.totalPayout)
        .slice(0, 10);
      const yearClass = year === 2022 ? "y2022" : "y2026";

      const html = rows.map((t, i) => `
        <div class="lb-row">
          <span class="lb-rank">${i + 1}</span>
          <span class="lb-who"><span class="flag">${t.flag}</span><span>${t.team}</span></span>
          <span class="lb-track">
            <span class="lb-fill ${yearClass}" style="width:${(t.totalPayout / overallMax * 100).toFixed(1)}%"
                  data-tip="<b>${t.team} · ${year}</b>${t.stage}, ${fmtUSD(t.totalPayout)} total payout"></span>
          </span>
          <span class="lb-value">${fmtUSD(t.totalPayout)}</span>
        </div>
      `).join("");

      const el = document.getElementById(containerId);
      el.innerHTML = html;
      el.querySelectorAll(".lb-fill[data-tip]").forEach(fill => {
        fill.addEventListener("mousemove", (e) => showTooltip(e, fill.dataset.tip));
        fill.addEventListener("mouseleave", hideTooltip);
      });
    }

    build(2022, "leaderboard-2022");
    build(2026, "leaderboard-2026");
  }

  // ---------------------------------------------------------------------
  // Full dataset table
  // ---------------------------------------------------------------------
  function renderFullTable() {
    const rows = [...D.teams].sort((a, b) => b.year - a.year || a.team.localeCompare(b.team));
    const tbody = document.querySelector("#full-table tbody");
    tbody.innerHTML = rows.map(t => `
      <tr style="border-bottom:1px solid var(--gridline)">
        <td style="padding:7px 10px">${t.flag} ${t.team}</td>
        <td style="padding:7px 10px">${t.year}</td>
        <td style="padding:7px 10px">${t.group}</td>
        <td style="padding:7px 10px">${t.stage}</td>
        <td style="padding:7px 10px">${t.wins}-${t.draws}-${t.losses}</td>
        <td style="padding:7px 10px">${fmtUSD(t.baseGuarantee)}</td>
        <td style="padding:7px 10px">${fmtUSD(t.performancePrize)}</td>
        <td style="padding:7px 10px; font-weight:700">${fmtUSD(t.totalPayout)}</td>
      </tr>
    `).join("");
  }

  // ---------------------------------------------------------------------
  // Copy buttons
  // ---------------------------------------------------------------------
  function wireCopyButtons() {
    document.querySelectorAll("[data-copy-target]").forEach(btn => {
      btn.addEventListener("click", () => {
        const el = document.getElementById(btn.dataset.copyTarget);
        const text = el.innerText;
        navigator.clipboard.writeText(text).then(() => {
          const original = btn.textContent;
          btn.textContent = "Copied";
          btn.classList.add("copied");
          setTimeout(() => { btn.textContent = original; btn.classList.remove("copied"); }, 1800);
        });
      });
    });
  }

  // ---------------------------------------------------------------------
  // Theme toggle
  // ---------------------------------------------------------------------
  function wireThemeToggle() {
    const btn = document.getElementById("theme-toggle");
    if (!btn) return;
    btn.addEventListener("click", () => {
      const root = document.documentElement;
      const current = root.getAttribute("data-theme");
      const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
      const next = current === "dark" ? "light" : current === "light" ? "dark" : (prefersDark ? "light" : "dark");
      root.setAttribute("data-theme", next);
      btn.textContent = next === "dark" ? "☀️ Light" : "🌙 Dark";
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    renderKpis();
    renderTierComparison();
    renderTierTotals();
    renderMovers();
    renderLeaderboards();
    renderExplorer();
    renderFullTable();
    wireCopyButtons();
    wireThemeToggle();
    document.getElementById("year").textContent = new Date().getFullYear();
  });
})();
