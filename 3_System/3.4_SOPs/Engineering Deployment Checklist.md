---
type: sop
owner: CTO / Lead Engineer
date-created: 2026-07-08
last-reviewed: 2026-07-08
status: Active
product-focus: General
---
## Purpose
To prevent downtime and ensure all code deployments to production are safe, tested, and reversible.

## Trigger
Before merging any feature branch into main and deploying to production.

## Steps
1. Ensure all unit and integration tests pass in CI/CD pipeline.
2. Verify that no PII or secure credentials are hardcoded in the codebase.
3. If changing database schemas, ensure migration scripts are tested on staging.
4. Notify the team in the #engineering Slack channel about the upcoming deployment.
5. Deploy to the staging environment and perform a manual sanity check.
6. Deploy to production.
7. Monitor logs for 15 minutes post-deployment for any anomaly spikes.

## Output
A successful, zero-downtime production deployment.

## Common Mistakes
- Skipping staging testing for "small" fixes, leading to unexpected edge-case crashes.

## Owner
CTO / Lead Engineer
