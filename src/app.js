const money = (value) =>
  new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(value);

const pct = (value) => `${(Number(value) * 100).toFixed(1)}%`;
const score = (value) => Number(value).toFixed(1);

const state = {
  payload: null,
  view: "growth",
};

function el(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

function renderMetric(label, value, detail) {
  const card = el("article", "metric-card");
  card.append(el("span", "", label));
  card.append(el("strong", "", value));
  card.append(el("em", "", detail));
  return card;
}

function renderSegmentTable(rows) {
  const table = el("table", "data-table");
  table.innerHTML = `
    <thead>
      <tr>
        <th>Journey</th>
        <th>Product</th>
        <th>Audience</th>
        <th>CTR</th>
        <th>Start rate</th>
        <th>Upside</th>
        <th>Move</th>
      </tr>
    </thead>
  `;
  const body = el("tbody");
  rows.forEach((row) => {
    const tr = el("tr");
    [
      row.segment_id,
      row.product_line,
      row.audience_segment,
      pct(row.click_through_rate),
      pct(row.application_start_rate),
      money(row.estimated_margin_upside),
      row.next_move,
    ].forEach((value) => tr.append(el("td", "", value)));
    body.append(tr);
  });
  table.append(body);
  return table;
}

function renderGrowth(payload) {
  const { summary, topSegments } = payload;
  const section = el("section", "surface active-surface");
  section.append(
    renderMetric("Portfolio CTR", pct(summary.portfolio_ctr), "click-out marketplace"),
    renderMetric("Margin", money(summary.variable_marketing_margin), "twelve-week synthetic model"),
    renderMetric("Top 8 upside", money(summary.top_8_estimated_margin_upside), "estimated margin opportunity"),
    renderMetric("Partner coverage", pct(summary.average_partner_coverage), "average journey coverage")
  );

  const grid = el("div", "split-grid");
  const panel = el("article", "panel wide-panel");
  panel.innerHTML = `
    <p class="eyebrow">Executive Growth Console</p>
    <h2>Prioritize the journey segments where customer friction and marketplace upside overlap.</h2>
    <p class="panel-copy">The score combines click-through gap, application-start gap, partner coverage, zero-result rate, lead quality, compliance sensitivity, and estimated variable marketing margin upside.</p>
  `;
  panel.append(renderSegmentTable(topSegments.slice(0, 7)));

  const aside = el("article", "panel decision-panel");
  aside.innerHTML = `
    <p class="eyebrow">Operating Readout</p>
    <h3>${topSegments[0].segment_id}: ${topSegments[0].next_move}</h3>
    <p>The highest-priority journey is a ${topSegments[0].product_line.toLowerCase()} experience for ${topSegments[0].audience_segment.toLowerCase()} traffic. It has ${pct(topSegments[0].partner_coverage)} partner coverage and ${pct(topSegments[0].zero_result_rate)} zero-result rate.</p>
    <div class="signal-stack">
      <span><b>${score(topSegments[0].priority_score)}</b> priority score</span>
      <span><b>${score(topSegments[0].lead_quality_score)}</b> lead quality</span>
      <span><b>${money(topSegments[0].variable_marketing_margin)}</b> modeled margin</span>
    </div>
  `;
  grid.append(panel, aside);
  section.append(grid);
  return section;
}

function renderRoadmap(payload) {
  const section = el("section", "surface active-surface");
  const header = el("article", "panel surface-header");
  header.innerHTML = `
    <p class="eyebrow">Roadmap Prioritization Studio</p>
    <h2>Translate marketplace opportunities into product initiatives a business leader can review.</h2>
    <p class="panel-copy">Each initiative is scored on customer value, business impact, confidence, effort, and compliance complexity.</p>
  `;
  section.append(header);

  const list = el("div", "roadmap-list");
  payload.roadmap.forEach((item, index) => {
    const card = el("article", "roadmap-card");
    card.innerHTML = `
      <div>
        <span class="rank">${String(index + 1).padStart(2, "0")}</span>
        <p class="eyebrow">${item.theme} / ${item.product_line}</p>
        <h3>${item.initiative}</h3>
        <p>${item.problem_statement}</p>
      </div>
      <div class="score-grid">
        <span><b>${item.customer_value}</b>Customer</span>
        <span><b>${item.business_impact}</b>Impact</span>
        <span><b>${item.confidence}</b>Confidence</span>
        <span><b>${item.effort}</b>Effort</span>
      </div>
      <footer>
        <strong>${score(item.priority_score)}</strong>
        <span>${item.success_metric}</span>
        <em>${item.decision}</em>
      </footer>
    `;
    list.append(card);
  });
  section.append(list);
  return section;
}

function renderExperiments(payload) {
  const section = el("section", "surface active-surface experiment-layout");
  const experiments = el("article", "panel");
  experiments.innerHTML = `
    <p class="eyebrow">Experiment Backlog</p>
    <h2>Define hypotheses before engineering capacity is spent.</h2>
    <p class="panel-copy">Experiment priority balances expected lift, confidence, compliance review time, and risk.</p>
  `;
  const expList = el("div", "experiment-list");
  payload.experiments.slice(0, 6).forEach((item) => {
    const card = el("article", "experiment-card");
    card.innerHTML = `
      <div>
        <b>${item.experiment_id}</b>
        <h3>${item.initiative}</h3>
        <p>${item.hypothesis}</p>
      </div>
      <dl>
        <div><dt>Metric</dt><dd>${item.primary_metric}</dd></div>
        <div><dt>Lift</dt><dd>${item.expected_lift_pct}%</dd></div>
        <div><dt>Review</dt><dd>${item.compliance_review_days} days</dd></div>
      </dl>
    `;
    expList.append(card);
  });
  experiments.append(expList);

  const readiness = el("article", "panel");
  readiness.innerHTML = `
    <p class="eyebrow">Launch Gates</p>
    <h2>Keep product velocity tied to legal, data, partner, and measurement readiness.</h2>
  `;
  const table = el("table", "data-table readiness-table");
  table.innerHTML = `
    <thead>
      <tr>
        <th>Initiative</th>
        <th>Legal</th>
        <th>Tracking</th>
        <th>Partner</th>
        <th>Score</th>
        <th>Blocker</th>
      </tr>
    </thead>
  `;
  const body = el("tbody");
  payload.readiness.slice(0, 8).forEach((item) => {
    const tr = el("tr");
    [
      item.initiative,
      item.legal_state,
      item.tracking_state,
      item.partner_state,
      item.readiness_score,
      item.blocker,
    ].forEach((value, index) => {
      const td = el("td", index > 0 && index < 4 ? `state-pill ${value}` : "", value);
      tr.append(td);
    });
    body.append(tr);
  });
  table.append(body);
  readiness.append(table);
  section.append(experiments, readiness);
  return section;
}

function renderPrd(payload) {
  const { prd, roadmap, topSegments } = payload;
  const section = el("section", "surface active-surface prd-layout");
  const brief = el("article", "panel prd-panel");
  brief.innerHTML = `
    <p class="eyebrow">PRD Brief</p>
    <h2>${prd.title}</h2>
    <div class="brief-grid">
      <div>
        <h3>Problem</h3>
        <p>${prd.problem}</p>
      </div>
      <div>
        <h3>Business goal</h3>
        <p>${prd.business_goal}</p>
      </div>
      <div>
        <h3>Primary metric</h3>
        <p>${prd.metric}</p>
      </div>
      <div>
        <h3>Target journey</h3>
        <p>${prd.target_segment}, ${topSegments[0].audience_segment}, ${topSegments[0].traffic_source}</p>
      </div>
    </div>
  `;

  const scope = el("article", "panel");
  scope.innerHTML = `
    <p class="eyebrow">Scope</p>
    <h2>What ships first</h2>
  `;
  const scopeList = el("ol", "scope-list");
  [
    "Instrument current click-out path and confirm event taxonomy.",
    "Launch a controlled experience for the highest-priority journey segment.",
    "Review compliant copy, disclosure placement, and partner availability before release.",
    "Report qualified click out, application start, lead quality, and variable marketing margin.",
  ].forEach((item) => scopeList.append(el("li", "", item)));
  scope.append(scopeList);

  const nonGoals = el("article", "panel");
  nonGoals.innerHTML = `
    <p class="eyebrow">Non Goals</p>
    <h2>Explicit boundaries</h2>
  `;
  const list = el("ul", "scope-list");
  prd.non_goals.forEach((item) => list.append(el("li", "", item)));
  nonGoals.append(list);

  const compare = el("article", "panel");
  compare.innerHTML = `
    <p class="eyebrow">Decision Context</p>
    <h2>${roadmap[0].initiative} is ranked above ${roadmap[1].initiative.toLowerCase()} because impact and confidence outweigh the added launch complexity.</h2>
    <p class="panel-copy">This gives the candidate a clear story for executive prioritization, experiment design, and cross-functional tradeoffs.</p>
  `;

  section.append(brief, scope, nonGoals, compare);
  return section;
}

function setView(view) {
  state.view = view;
  document.querySelectorAll("[data-view]").forEach((button) => {
    button.classList.toggle("is-active", button.dataset.view === view);
  });
  render();
}

function render() {
  const root = document.querySelector("#surface-root");
  root.innerHTML = "";
  if (!state.payload) return;
  const views = {
    growth: renderGrowth,
    roadmap: renderRoadmap,
    experiments: renderExperiments,
    prd: renderPrd,
  };
  root.append(views[state.view](state.payload));
}

async function init() {
  const response = await fetch("analysis/outputs/app_payload.json");
  state.payload = await response.json();
  document.querySelectorAll("[data-view]").forEach((button) => {
    button.addEventListener("click", () => setView(button.dataset.view));
  });
  render();
}

init();
