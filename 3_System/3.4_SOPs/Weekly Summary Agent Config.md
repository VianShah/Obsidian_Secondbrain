---
type: agent-config
date-created: 2026-07-08
status: Active
trigger: Cron (Every Friday 17:00 IST)
---
# Weekly Founder Summary Agent Config

## Trigger
Runs automatically via /obsidian-recurring every Friday at 17:00 IST.

## Execution Logic
1. **Scan Meetings/**: Filter for date within the last 7 days. Extract all ## Decisions and ## Action Items.
2. **Scan Decision Log/**: Filter for date within the last 7 days.
3. **Scan Competitors/**: Filter for last-updated within the last 7 days.
4. **Scan Customers/**: Aggregate all status changes and meeting notes for active/prospect clients.
5. **Synthesis**: Run /vault-deep-synthesis prompt against the gathered context.
6. **Output**: Write to Company Wiki/Weekly Summaries/YYYY-MM-DD.md using Template C7.

## Fallback
If the agent fails to run, Vian can trigger it manually using /obsidian-recap --week.
