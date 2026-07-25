---
name: obsidian-recap
description: Triggers the weekly_recap.py script to generate the Weekly Founder Summary (or runs it manually).
---
# /obsidian-recap Skill

## Purpose
Execute the Weekly Reporting Cadence. This is normally triggered automatically every Friday at 8:00 PM by Windows Task Scheduler via `weekly_recap.py`, but can be invoked manually.

## Execution Steps
1. **Scan Full Vault**: Scan across the 3 domains for files updated this week (Mon-Fri):
   - `2_Business_Ops/2.5_Meetings/` -> all meetings this week
   - `2_Business_Ops/2.3_Decision_Logs/` -> all decisions made
   - `1_Team_Ops/1.1_Daily_Standups/` -> all standup entries
   - `1_Team_Ops/1.3_Active_Projects/` -> project status changes
   - `2_Business_Ops/2.1_Customer_Intel/` -> open issues
2. **Read Template**: Read `C:\Users\Vian C S SHAH\Desktop\Obsidian\3_System\3.1_Templates\Weekly Founder Summary.md`.
3. **Synthesize**: Generate a structured summary with: Wins of the Week, Deliverables Completed, Plan of Action for Next Week, Blockers & Escalations, and Action Items.
4. **Save**: Save to `C:\Users\Vian C S SHAH\Desktop\Obsidian\Company Wiki\Weekly Summaries\YYYY-MM-DD.md`.
5. **Confirm**: Provide the user with a brief overview of the generated report.
