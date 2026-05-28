# Methodology

## Data generation

The synthetic data is generated with a fixed random seed. It models common regulated marketplace structure: product lines, traffic sources, audience intent, partner offer coverage, click-out revenue, marketing cost, compliance sensitivity, and launch readiness.

## Segment scoring

Journey priority combines estimated margin upside, click-through gap, application-start gap, partner coverage gap, zero-result rate, lead quality, and compliance sensitivity.

## Roadmap scoring

Roadmap priority uses customer value, business impact, confidence, effort, and compliance complexity. This mirrors product tradeoff discussions where business leaders want growth, customers need clearer choices, and legal/compliance gates must be respected.

## Experiment scoring

Experiment priority weights expected lift, confidence, compliance review time, and compliance complexity. It is a transparent decision model, not a statistical causal model.
