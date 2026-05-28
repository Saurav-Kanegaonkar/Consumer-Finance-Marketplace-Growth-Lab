import csv
import json
import math
import random
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "analysis" / "outputs"
ANALYSIS_DIR = ROOT / "analysis"

SEED = 70427
rng = random.Random(SEED)


def clamp(value, low, high):
    return max(low, min(high, value))


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def money(value):
    return f"${value:,.0f}"


def pct(value):
    return f"{value:.1f}%"


def build_segments():
    product_lines = [
        ("Credit cards", 1.12, 0.155, 0.39, 0.62),
        ("Deposit accounts", 0.91, 0.098, 0.31, 0.48),
    ]
    traffic_sources = [
        ("Organic SEO", 0.83, 0.33),
        ("Paid search", 1.24, 0.78),
        ("Marketplace partner", 0.94, 0.46),
        ("Email reactivation", 0.58, 0.21),
        ("Mobile app", 0.66, 0.18),
        ("Rate table", 0.76, 0.27),
    ]
    audiences = [
        ("Prime rewards optimizer", 1.16, 0.87, "high"),
        ("Balance transfer seeker", 1.04, 0.72, "medium"),
        ("Thin file builder", 0.78, 0.55, "high"),
        ("High yield rate shopper", 0.93, 0.76, "medium"),
        ("Small business owner", 0.72, 0.63, "high"),
        ("Emergency cash planner", 0.86, 0.57, "high"),
    ]
    owners = ["Consumer PM", "Growth PM", "Marketplace PM", "Partner PM"]
    stages = ["Compare", "Eligibility", "Offer detail", "Click out", "Revisit"]

    rows = []
    index = 1
    for product_line, volume_factor, base_ctr, base_start, payout_factor in product_lines:
        for traffic_source, source_factor, paid_pressure in traffic_sources:
            for audience, intent_factor, approval_confidence, sensitivity in audiences:
                if product_line == "Deposit accounts" and audience in {
                    "Balance transfer seeker",
                    "Thin file builder",
                    "Emergency cash planner",
                }:
                    continue
                if product_line == "Credit cards" and audience == "High yield rate shopper":
                    continue
                monthly_visits = int(rng.uniform(14500, 72000) * volume_factor * source_factor * intent_factor)
                rows.append(
                    {
                        "segment_id": f"SEG{index:03d}",
                        "product_line": product_line,
                        "traffic_source": traffic_source,
                        "audience_segment": audience,
                        "journey_stage": rng.choice(stages),
                        "monthly_visits_base": monthly_visits,
                        "baseline_ctr": round(clamp(base_ctr * rng.uniform(0.74, 1.22), 0.055, 0.24), 4),
                        "baseline_application_start": round(clamp(base_start * rng.uniform(0.68, 1.2), 0.16, 0.52), 4),
                        "approval_confidence": round(clamp(approval_confidence * rng.uniform(0.82, 1.08), 0.36, 0.92), 3),
                        "paid_pressure": round(paid_pressure, 2),
                        "payout_factor": round(payout_factor * rng.uniform(0.85, 1.24), 3),
                        "partner_depth": rng.randint(3, 11),
                        "compliance_sensitivity": sensitivity,
                        "primary_owner": rng.choice(owners),
                    }
                )
                index += 1
    return rows


def build_partner_supply():
    rows = []
    partners = [
        ("P001", "Credit cards", "Cash back cards", 10.5),
        ("P002", "Credit cards", "Travel rewards cards", 13.8),
        ("P003", "Credit cards", "Balance transfer cards", 15.2),
        ("P004", "Credit cards", "Credit builder cards", 7.1),
        ("P005", "Credit cards", "Small business cards", 18.4),
        ("P006", "Deposit accounts", "High yield savings", 4.4),
        ("P007", "Deposit accounts", "Checking bonus", 5.2),
        ("P008", "Deposit accounts", "Certificate of deposit", 3.6),
        ("P009", "Deposit accounts", "Cash management account", 6.0),
    ]
    for partner_id, product_line, offer_family, payout in partners:
        fill_rate = rng.uniform(0.64, 0.96)
        review_state = rng.choices(
            ["approved", "approved with conditions", "copy review needed"],
            weights=[0.58, 0.29, 0.13],
        )[0]
        rows.append(
            {
                "partner_id": partner_id,
                "product_line": product_line,
                "offer_family": offer_family,
                "economics_model": rng.choice(["CPC", "CPA", "hybrid bounty"]),
                "average_payout": round(payout * rng.uniform(0.86, 1.22), 2),
                "fill_rate": round(fill_rate, 3),
                "capacity_index": round(rng.uniform(0.54, 1.0), 3),
                "compliance_status": review_state,
                "partner_priority": rng.choice(["core", "growth", "watch"]),
            }
        )
    return rows


def segment_partner_fit(segment, partners):
    eligible = [p for p in partners if p["product_line"] == segment["product_line"]]
    avg_fill = sum(float(p["fill_rate"]) for p in eligible) / len(eligible)
    avg_payout = sum(float(p["average_payout"]) for p in eligible) / len(eligible)
    avg_capacity = sum(float(p["capacity_index"]) for p in eligible) / len(eligible)
    return avg_fill, avg_payout, avg_capacity


def build_weekly_metrics(segments, partners):
    weeks = [f"2026-W{w:02d}" for w in range(1, 13)]
    rows = []
    for segment in segments:
        avg_fill, avg_payout, avg_capacity = segment_partner_fit(segment, partners)
        base_visits = int(segment["monthly_visits_base"]) / 4.33
        paid_pressure = float(segment["paid_pressure"])
        partner_depth = int(segment["partner_depth"])
        compliance_drag = {"medium": 0.965, "high": 0.93}.get(segment["compliance_sensitivity"], 1.0)
        for week_index, week in enumerate(weeks, start=1):
            seasonality = 1 + 0.09 * math.sin(week_index / 12 * math.pi * 2)
            traffic_noise = rng.uniform(0.88, 1.15)
            visits = int(base_visits * seasonality * traffic_noise)
            partner_coverage = clamp(avg_fill * (0.76 + partner_depth / 18) * rng.uniform(0.92, 1.08), 0.45, 0.99)
            offer_relevance = clamp(
                float(segment["approval_confidence"]) * 0.58
                + partner_coverage * 0.28
                + rng.uniform(0.02, 0.13),
                0.35,
                0.94,
            )
            ctr = clamp(
                float(segment["baseline_ctr"])
                * (0.78 + offer_relevance * 0.58)
                * compliance_drag
                * rng.uniform(0.91, 1.12),
                0.035,
                0.31,
            )
            clickouts = int(visits * ctr)
            app_start_rate = clamp(
                float(segment["baseline_application_start"])
                * (0.72 + offer_relevance * 0.43)
                * rng.uniform(0.9, 1.1),
                0.1,
                0.62,
            )
            application_starts = int(clickouts * app_start_rate)
            zero_result_rate = clamp((1 - partner_coverage) * rng.uniform(0.35, 0.74), 0.008, 0.32)
            trust_content_views = int(visits * clamp(0.08 + paid_pressure * 0.05 + zero_result_rate * 0.18, 0.07, 0.26))
            revenue = clickouts * avg_payout * float(segment["payout_factor"]) * rng.uniform(0.89, 1.12)
            marketing_cost = visits * (0.18 + paid_pressure * 1.35) * rng.uniform(0.86, 1.18)
            margin = revenue - marketing_cost
            lead_quality_score = clamp(
                100
                * (float(segment["approval_confidence"]) * 0.38 + offer_relevance * 0.34 + partner_coverage * 0.28)
                - zero_result_rate * 18
                + rng.uniform(-4, 4),
                35,
                97,
            )
            rows.append(
                {
                    "week": week,
                    "segment_id": segment["segment_id"],
                    "visits": visits,
                    "qualified_sessions": int(visits * clamp(0.62 + offer_relevance * 0.24, 0.5, 0.91)),
                    "clickouts": clickouts,
                    "application_starts": application_starts,
                    "click_through_rate": round(ctr, 4),
                    "application_start_rate": round(app_start_rate, 4),
                    "partner_coverage": round(partner_coverage, 4),
                    "zero_result_rate": round(zero_result_rate, 4),
                    "trust_content_views": trust_content_views,
                    "revenue": round(revenue, 2),
                    "marketing_cost": round(marketing_cost, 2),
                    "variable_marketing_margin": round(margin, 2),
                    "lead_quality_score": round(lead_quality_score, 1),
                }
            )
    return rows


def aggregate_segments(segments, weekly_rows):
    by_segment = {row["segment_id"]: dict(row) for row in segments}
    facts = {}
    for row in weekly_rows:
        segment_id = row["segment_id"]
        bucket = facts.setdefault(
            segment_id,
            {
                "visits": 0,
                "qualified_sessions": 0,
                "clickouts": 0,
                "application_starts": 0,
                "revenue": 0.0,
                "marketing_cost": 0.0,
                "variable_marketing_margin": 0.0,
                "trust_content_views": 0,
                "lead_quality_score": [],
                "partner_coverage": [],
                "zero_result_rate": [],
            },
        )
        for key in ["visits", "qualified_sessions", "clickouts", "application_starts", "trust_content_views"]:
            bucket[key] += int(row[key])
        for key in ["revenue", "marketing_cost", "variable_marketing_margin"]:
            bucket[key] += float(row[key])
        bucket["lead_quality_score"].append(float(row["lead_quality_score"]))
        bucket["partner_coverage"].append(float(row["partner_coverage"]))
        bucket["zero_result_rate"].append(float(row["zero_result_rate"]))

    rows = []
    for segment_id, values in facts.items():
        segment = by_segment[segment_id]
        ctr = values["clickouts"] / values["visits"]
        start_rate = values["application_starts"] / max(values["clickouts"], 1)
        margin_rate = values["variable_marketing_margin"] / max(values["revenue"], 1)
        avg_coverage = sum(values["partner_coverage"]) / len(values["partner_coverage"])
        avg_zero = sum(values["zero_result_rate"]) / len(values["zero_result_rate"])
        avg_quality = sum(values["lead_quality_score"]) / len(values["lead_quality_score"])
        product_target_ctr = 0.155 if segment["product_line"] == "Credit cards" else 0.098
        product_target_start = 0.39 if segment["product_line"] == "Credit cards" else 0.31
        upside_clicks = max(product_target_ctr - ctr, 0) * values["visits"]
        estimated_margin_upside = upside_clicks * (values["revenue"] / max(values["clickouts"], 1)) * max(margin_rate, 0.18)
        priority_score = (
            min(estimated_margin_upside / 9000, 34)
            + max(product_target_ctr - ctr, 0) * 100
            + max(product_target_start - start_rate, 0) * 42
            + (1 - avg_coverage) * 24
            + avg_zero * 45
            + (100 - avg_quality) * 0.16
            + {"medium": 3, "high": 6}.get(segment["compliance_sensitivity"], 0)
        )
        next_move = "Improve offer match"
        if avg_zero > 0.16:
            next_move = "Add partner coverage"
        elif start_rate < product_target_start * 0.82:
            next_move = "Rewrite click out handoff"
        elif margin_rate < 0.28:
            next_move = "Shift traffic mix"
        elif avg_quality < 68:
            next_move = "Tighten eligibility cues"
        rows.append(
            {
                "segment_id": segment_id,
                "product_line": segment["product_line"],
                "traffic_source": segment["traffic_source"],
                "audience_segment": segment["audience_segment"],
                "visits": values["visits"],
                "clickouts": values["clickouts"],
                "application_starts": values["application_starts"],
                "click_through_rate": round(ctr, 4),
                "application_start_rate": round(start_rate, 4),
                "partner_coverage": round(avg_coverage, 4),
                "zero_result_rate": round(avg_zero, 4),
                "lead_quality_score": round(avg_quality, 1),
                "revenue": round(values["revenue"], 2),
                "variable_marketing_margin": round(values["variable_marketing_margin"], 2),
                "margin_rate": round(margin_rate, 4),
                "estimated_margin_upside": round(estimated_margin_upside, 2),
                "priority_score": round(priority_score, 1),
                "next_move": next_move,
                "primary_owner": segment["primary_owner"],
            }
        )
    return sorted(rows, key=lambda r: r["priority_score"], reverse=True)


def build_roadmap(segment_queue):
    templates = [
        ("Eligibility confidence tiles", "Show clearer approval and fit signals before click out", "Acquisition"),
        ("Deposit rate comparison refresh", "Improve rate table freshness and partner offer clarity", "Engagement"),
        ("Partner capacity aware routing", "Throttle click out surfaces when partner coverage drops", "Platform"),
        ("Saved product shortlist", "Let shoppers save and compare credit card or deposit offers", "Retention"),
        ("Click out handoff checklist", "Reduce drop-off with lightweight handoff context", "Conversion"),
        ("Regulated copy component library", "Standardize claims, fee language, and review-ready modules", "Compliance"),
        ("Organic journey expansion", "Add educational entry points for high-intent organic sessions", "Acquisition"),
        ("Reactivation offer digest", "Send personalized revisit prompts for warm shoppers", "Retention"),
    ]
    rows = []
    for index, (name, problem, theme) in enumerate(templates, start=1):
        top = segment_queue[(index - 1) % len(segment_queue)]
        customer_value = rng.randint(62, 96)
        business_impact = rng.randint(58, 98)
        confidence = rng.randint(54, 92)
        effort = rng.randint(24, 82)
        compliance_complexity = rng.randint(18, 78)
        engineering_dependency = rng.choice(["front-end", "data platform", "partner API", "analytics", "design system"])
        score = (
            customer_value * 0.28
            + business_impact * 0.35
            + confidence * 0.18
            - effort * 0.13
            - compliance_complexity * 0.06
        )
        rows.append(
            {
                "initiative_id": f"INIT{index:02d}",
                "initiative": name,
                "theme": theme,
                "problem_statement": problem,
                "primary_segment": top["segment_id"],
                "product_line": top["product_line"],
                "customer_value": customer_value,
                "business_impact": business_impact,
                "confidence": confidence,
                "effort": effort,
                "compliance_complexity": compliance_complexity,
                "engineering_dependency": engineering_dependency,
                "priority_score": round(score, 1),
                "success_metric": rng.choice(
                    [
                        "qualified click out rate",
                        "application start rate",
                        "revenue per session",
                        "zero result rate",
                        "variable marketing margin",
                    ]
                ),
                "decision": "Build next" if score >= 55 else "Discovery",
            }
        )
    return sorted(rows, key=lambda r: r["priority_score"], reverse=True)


def build_experiments(roadmap):
    rows = []
    hypotheses = [
        "Clearer fit language will improve click confidence without lowering lead quality.",
        "Partner-aware ranking will reduce zero-result sessions and protect margin.",
        "A lighter comparison step will increase application starts from click out traffic.",
        "Compliance-ready copy modules will shorten launch cycle time.",
        "Personalized revisit prompts will improve return sessions from high-intent shoppers.",
        "Fresh rate and fee cues will increase deposit account click outs.",
    ]
    for index, initiative in enumerate(roadmap, start=1):
        expected_lift = rng.uniform(2.4, 11.8)
        sample_size = rng.randint(18000, 96000)
        review_days = rng.randint(4, 18)
        confidence = int(initiative["confidence"])
        complexity = int(initiative["compliance_complexity"])
        experiment_score = expected_lift * 5 + confidence * 0.35 - review_days * 0.75 - complexity * 0.08
        rows.append(
            {
                "experiment_id": f"EXP{index:02d}",
                "initiative_id": initiative["initiative_id"],
                "initiative": initiative["initiative"],
                "hypothesis": hypotheses[(index - 1) % len(hypotheses)],
                "primary_metric": initiative["success_metric"],
                "expected_lift_pct": round(expected_lift, 1),
                "minimum_sample_size": sample_size,
                "compliance_review_days": review_days,
                "risk_level": "high" if complexity > 63 else "medium" if complexity > 38 else "low",
                "owner": rng.choice(["Product", "Analytics", "Design", "Marketing", "Legal partner"]),
                "status": rng.choice(["ready for review", "needs event spec", "in design", "queued"]),
                "experiment_score": round(experiment_score, 1),
            }
        )
    return sorted(rows, key=lambda r: r["experiment_score"], reverse=True)


def build_launch_readiness(roadmap):
    rows = []
    states = ["green", "yellow", "red"]
    for item in roadmap:
        legal = rng.choices(states, weights=[0.48, 0.38, 0.14])[0]
        tracking = rng.choices(states, weights=[0.55, 0.32, 0.13])[0]
        partner = rng.choices(states, weights=[0.5, 0.35, 0.15])[0]
        data_quality = rng.choices(states, weights=[0.61, 0.28, 0.11])[0]
        state_score = {"green": 25, "yellow": 15, "red": 4}
        readiness = state_score[legal] + state_score[tracking] + state_score[partner] + state_score[data_quality]
        blocker = "None"
        if "red" in [legal, tracking, partner, data_quality]:
            blocker = rng.choice(["Claims review", "Event taxonomy", "Partner feed coverage", "Metric QA"])
        elif readiness < 76:
            blocker = rng.choice(["Review follow-up", "Launch checklist", "Owner alignment"])
        rows.append(
            {
                "initiative_id": item["initiative_id"],
                "initiative": item["initiative"],
                "legal_state": legal,
                "tracking_state": tracking,
                "partner_state": partner,
                "data_quality_state": data_quality,
                "readiness_score": readiness,
                "blocker": blocker,
                "next_gate": "Ship candidate" if readiness >= 84 else "Resolve launch gate",
            }
        )
    return sorted(rows, key=lambda r: r["readiness_score"])


def build_summary(segment_queue, roadmap, experiments, readiness):
    total_visits = sum(int(r["visits"]) for r in segment_queue)
    total_clickouts = sum(int(r["clickouts"]) for r in segment_queue)
    total_margin = sum(float(r["variable_marketing_margin"]) for r in segment_queue)
    total_upside = sum(float(r["estimated_margin_upside"]) for r in segment_queue[:8])
    avg_coverage = sum(float(r["partner_coverage"]) for r in segment_queue) / len(segment_queue)
    avg_start = sum(float(r["application_start_rate"]) for r in segment_queue) / len(segment_queue)
    blocked = len([r for r in readiness if r["readiness_score"] < 76])
    return {
        "seed": SEED,
        "segment_count": len(segment_queue),
        "weekly_rows": len(segment_queue) * 12,
        "total_visits": total_visits,
        "total_clickouts": total_clickouts,
        "portfolio_ctr": round(total_clickouts / total_visits, 4),
        "average_application_start_rate": round(avg_start, 4),
        "average_partner_coverage": round(avg_coverage, 4),
        "variable_marketing_margin": round(total_margin, 2),
        "top_8_estimated_margin_upside": round(total_upside, 2),
        "top_initiative": roadmap[0]["initiative"],
        "top_experiment": experiments[0]["experiment_id"],
        "launch_gates_blocked": blocked,
    }


def write_docs(summary, segment_queue, roadmap, experiments, readiness):
    ANALYSIS_DIR.mkdir(exist_ok=True)
    top_segment = segment_queue[0]
    top_initiative = roadmap[0]
    top_experiment = experiments[0]
    executive = f"""# Executive Findings

## What I analyzed

I generated a deterministic synthetic operating model for a consumer financial services marketplace across credit card and deposit account journeys. The data connects traffic source, audience intent, partner coverage, click-out economics, roadmap priority, experiment readiness, and launch governance.

## Findings

- The highest-priority journey is {top_segment["segment_id"]}, a {top_segment["product_line"].lower()} segment reached through {top_segment["traffic_source"].lower()}.
- The top journey has {pct(float(top_segment["click_through_rate"]) * 100)} click-through rate, {pct(float(top_segment["application_start_rate"]) * 100)} application-start rate, and {money(float(top_segment["estimated_margin_upside"]))} estimated twelve-week margin upside.
- The leading roadmap initiative is {top_initiative["initiative"]}, with a weighted priority score of {top_initiative["priority_score"]}.
- The strongest experiment candidate is {top_experiment["experiment_id"]}, focused on {top_experiment["primary_metric"]}, with {pct(float(top_experiment["expected_lift_pct"]))} expected lift.
- {summary["launch_gates_blocked"]} initiatives need launch gate resolution before they should move to build or release.

## Recommendation

Use the product priority queue to align business, product, analytics, marketing, engineering, and compliance leaders around a small number of measurable journey improvements. The artifact is intentionally transparent so every score can be challenged and tuned in a product review.
"""
    (ANALYSIS_DIR / "executive_findings.md").write_text(executive)

    methodology = """# Methodology

## Data generation

The synthetic data is generated with a fixed random seed. It models common regulated marketplace structure: product lines, traffic sources, audience intent, partner offer coverage, click-out revenue, marketing cost, compliance sensitivity, and launch readiness.

## Segment scoring

Journey priority combines estimated margin upside, click-through gap, application-start gap, partner coverage gap, zero-result rate, lead quality, and compliance sensitivity.

## Roadmap scoring

Roadmap priority uses customer value, business impact, confidence, effort, and compliance complexity. This mirrors product tradeoff discussions where business leaders want growth, customers need clearer choices, and legal/compliance gates must be respected.

## Experiment scoring

Experiment priority weights expected lift, confidence, compliance review time, and compliance complexity. It is a transparent decision model, not a statistical causal model.
"""
    (ANALYSIS_DIR / "methodology.md").write_text(methodology)

    plan = """# Analysis Plan

1. Segment consumer finance journeys by product line, traffic source, audience intent, and marketplace supply.
2. Measure click-out conversion, application-start rate, partner coverage, zero-result rate, lead quality, revenue, cost, and variable marketing margin.
3. Rank journey opportunities by upside, customer friction, marketplace health, and compliance sensitivity.
4. Convert the opportunity queue into roadmap initiatives with explicit product themes, owners, metrics, and dependencies.
5. Score experiments and launch gates so the artifact supports product strategy and execution, not just reporting.
"""
    (ANALYSIS_DIR / "analysis_plan.md").write_text(plan)

    sql = """-- Segment priority review
select
  segment_id,
  product_line,
  traffic_source,
  audience_segment,
  priority_score,
  estimated_margin_upside,
  next_move
from segment_priority_queue
order by priority_score desc
limit 10;

-- Roadmap initiatives ready for business review
select
  initiative_id,
  initiative,
  theme,
  priority_score,
  success_metric,
  decision
from roadmap_priority_queue
where priority_score >= 55
order by priority_score desc;

-- Launch gate blockers
select
  initiative_id,
  initiative,
  readiness_score,
  blocker,
  next_gate
from launch_readiness
where readiness_score < 76
order by readiness_score asc;
"""
    (ANALYSIS_DIR / "sql_checks.sql").write_text(sql)

    data_readme = """# Data README

All datasets in this folder are deterministic synthetic data generated by `scripts/score_operating_data.py`. They do not represent real consumer, partner, lender, bank, campaign, account, credit, deposit, or company performance data.

The synthetic structure is modeled on common regulated consumer-finance marketplace operations: product comparison journeys, click-out monetization, partner supply, paid and organic traffic, offer relevance, experimentation, compliance review, and launch readiness.
"""
    (DATA_DIR / "README.md").write_text(data_readme)

    dictionary = """# Data Dictionary

| Table | Grain | Purpose |
|---|---|---|
| journey_segments.csv | Product journey segment | Product line, traffic source, audience, owner, baseline funnel assumptions, and compliance sensitivity |
| partner_supply.csv | Marketplace partner offer family | Partner coverage, payout model, fill rate, capacity, and compliance status |
| weekly_funnel_metrics.csv | Segment by week | Visits, click outs, application starts, partner coverage, zero-result rate, revenue, cost, margin, and lead quality |
| roadmap_initiatives.csv | Product initiative | Product theme, problem statement, score inputs, success metric, and dependency |
| experiment_backlog.csv | Experiment candidate | Hypothesis, primary metric, expected lift, sample size, review effort, risk, owner, and status |
| launch_readiness.csv | Initiative launch gate | Legal, tracking, partner, and data-quality readiness states |
"""
    (ROOT / "data_dictionary.md").write_text(dictionary)


def write_payload(summary, segment_queue, roadmap, experiments, readiness):
    payload = {
        "summary": summary,
        "topSegments": segment_queue[:12],
        "roadmap": roadmap,
        "experiments": experiments,
        "readiness": readiness,
        "prd": {
            "title": roadmap[0]["initiative"],
            "problem": roadmap[0]["problem_statement"],
            "target_segment": roadmap[0]["primary_segment"],
            "metric": roadmap[0]["success_metric"],
            "business_goal": "Increase qualified click outs and variable marketing margin while preserving consumer confidence and compliant launch execution.",
            "non_goals": [
                "Do not build a credit decisioning model.",
                "Do not represent synthetic data as real marketplace performance.",
                "Do not ship surfaces without legal, tracking, partner, and data-quality gates.",
            ],
        },
    }
    (OUTPUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2))
    (OUTPUT_DIR / "app_payload.json").write_text(json.dumps(payload, indent=2))


def main():
    DATA_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    segments = build_segments()
    partners = build_partner_supply()
    weekly = build_weekly_metrics(segments, partners)
    segment_queue = aggregate_segments(segments, weekly)
    roadmap = build_roadmap(segment_queue)
    experiments = build_experiments(roadmap)
    readiness = build_launch_readiness(roadmap)
    summary = build_summary(segment_queue, roadmap, experiments, readiness)

    write_csv(DATA_DIR / "journey_segments.csv", segments, list(segments[0].keys()))
    write_csv(DATA_DIR / "partner_supply.csv", partners, list(partners[0].keys()))
    write_csv(DATA_DIR / "weekly_funnel_metrics.csv", weekly, list(weekly[0].keys()))
    write_csv(DATA_DIR / "roadmap_initiatives.csv", roadmap, list(roadmap[0].keys()))
    write_csv(DATA_DIR / "experiment_backlog.csv", experiments, list(experiments[0].keys()))
    write_csv(DATA_DIR / "launch_readiness.csv", readiness, list(readiness[0].keys()))

    write_csv(OUTPUT_DIR / "segment_priority_queue.csv", segment_queue, list(segment_queue[0].keys()))
    write_csv(OUTPUT_DIR / "roadmap_priority_queue.csv", roadmap, list(roadmap[0].keys()))
    write_csv(OUTPUT_DIR / "experiment_scorecard.csv", experiments, list(experiments[0].keys()))
    write_csv(OUTPUT_DIR / "launch_readiness.csv", readiness, list(readiness[0].keys()))

    write_docs(summary, segment_queue, roadmap, experiments, readiness)
    write_payload(summary, segment_queue, roadmap, experiments, readiness)

    print("Generated consumer finance marketplace growth product artifact data")
    print(f"Segments scored: {summary['segment_count']}")
    print(f"Portfolio CTR: {pct(summary['portfolio_ctr'] * 100)}")
    print(f"Top 8 estimated margin upside: {money(summary['top_8_estimated_margin_upside'])}")
    print(f"Top initiative: {summary['top_initiative']}")


if __name__ == "__main__":
    main()
