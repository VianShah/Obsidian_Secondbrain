---
name: obsidian-ingest
description: Triggers the agent to take raw unstructured notes, text, or data and format it perfectly as a corresponding markdown note (standup, meeting, customer, decision, etc.) using the vault templates.
---
# /obsidian-ingest Skill

## Purpose
Take messy, unstructured input (like a Slack thread, email dump, or voice memo transcript) and act as a universal smart router, formatting it perfectly into the correct domain folder within the Predixion_OS vault.

## Execution Steps
1. **Analyze Input**: Read the provided file (e.g., from an inbox folder, which might be an audio file you need to run `transcribe_only.py` on) or text. 
2. **Draft the Note**: Apply the raw input into the appropriate template based on what you think it is (Standup, Meeting Note, Decision, etc.).
3. **Cache in Company Wiki**: 
   - Save this drafted, formatted note directly into the `Company Wiki/` folder as a cache.
4. **Suggest Tags & Destination**:
   - Reply to the user in the chat: "I have parsed this file and temporarily cached it in the Company Wiki."
   - Provide them with a list of suggested tags that reflect the ideal place or type of content (e.g., #team, #standups, #projects, #business-ops, #clients, #competitors).
   - Ask the user: "Does this look correct? Please confirm the tags and the final folder destination (e.g., 1_Team_Ops/1.1_Daily_Standups)."
   - **WAIT** for the user's feedback.
5. **Finalize & Move (After Approval)**:
   - Once the user confirms the tags and folder, update the file's frontmatter with those tags.
   - Move the file from `Company Wiki/` to the exact specified folder (e.g., `1_Team_Ops/1.1_Daily_Standups/YYYY-MM-DD - [Name].md`).
6. **Sync People**: If this involves a team member meeting, proactively run `C:\Users\Vian C S SHAH\Desktop\Obsidian\3_System\3.3_Assets\Scripts\sync_people.py` using your command execution tool.
7. **CRM Update**: If this involves a customer meeting, you MUST explicitly edit the corresponding client's file in `2.1_Customer_Intel/` and update their `last_contact` property to today's date so the dormancy dashboards update.
8. **Confirm**: Reply to the user that the file was ingested successfully into the correct domain.
