-- Segment priority review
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
