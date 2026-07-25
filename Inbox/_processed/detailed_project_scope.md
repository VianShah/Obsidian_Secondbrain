# Predixion AI Knowledge Vault: Detailed Project Scope

This document provides a highly detailed breakdown of the Predixion AI Knowledge Vault (internally referred to as `Obsidian_Secondbrain`). 

## 1. Project Vision & Core Paradigm
The vault is designed as a **Knowledge Operating System** whose primary consumer is **future AI**, rather than human readers. The owner relies on AI agents to retrieve, synthesize, and connect information across years of accumulated knowledge. Consequently, every piece of information must be highly structured, heavily cross-linked, and contextually complete.

## 2. Directory Architecture & Taxonomy

### `1_Team_Ops/` (Internal Operations)
Manages the internal workings of the Predixion AI team.
- **`1.1_Daily_Standups/`**: Stores daily status updates for team members.
- **`1.2_Team_Directory/`**: Structured profiles for all internal employees.
- **`1.3_Active_Projects/`**: Tracking nodes for ongoing internal and external projects.

### `2_Business_Ops/` (Commercial Operations)
The central nervous system for business intelligence.
- **`2.1_Customer_Intel/`**: Segmented profiles for Enterprise and Digital-Native clients.
- **`2.2_Competitor_Matrix/`**: Competitive intelligence and tracking.
- **`2.3_Decision_Logs/`**: Accountability engine documenting strategic decisions and their outcomes.
- **`2.4_Brand_Strategy/`**: Core branding, messaging, and positioning guidelines.
- **`2.5_Meetings/`**: Mandatory logs for all internal and client calls (must be logged within 30 minutes).
- **`2.6_Investors/`**: Updates and metrics for stakeholders.
- **`Hiring/`**: Candidate pipelines and interview notes.

### `3_System/` (The Engine Room)
Houses the automation, templates, and foundational logic.
- **`3.1_Templates/`**: Standardized scaffolds (e.g., `Meeting Note.md`, `Decision Log Entry.md`, `Customer Profile.md`, `Weekly Founder Summary.md`) to enforce data consistency.
- **`3.3_Assets/Scripts/`**: Python-based automation scripts (detailed in Section 4).
- **`3.4_SOPs/`**: Standard Operating Procedures.
- **`3.5_Bases/`**: Dataview query bases for dynamic dashboards.

### Automated Ingestion Zones
- **`Inbox/`**: A hot-folder drop zone for raw files (PDFs, Audio, Text).
- **`Inputs/`**: Auto-populated logs from App Connectors (e.g., `Slack_Log.md`, `Email_Log.md`), preserving source content verbatim.
- **`Company Wiki/`**: Staging cache for newly ingested notes awaiting human review.

## 3. AI Agent Skills (`.agents/skills/`)
The AI agent is equipped with 9 specialized custom skills to interact with and manage the vault:
1. **`obsidian-ingest`**: Transforms raw unstructured notes/audio into formatted markdown using vault templates.
2. **`obsidian-find`**: Performs semantic and keyword searches across the vault for business intelligence.
3. **`obsidian-recap`**: Generates the "Weekly Founder Summary" by synthesizing recent data.
4. **`transcript-analysis`**: Extracts actionable insights from call transcripts.
5. **`kollect-deck`**: Generates materials specific to the 'KOLLECT' product line.
6. **`voiz-sop`**: Manages Standard Operating Procedures specific to the 'VOIZ' product line.
7. **`intern-brief`**: Creates structured briefings for team members.
8. **`proposal`**: Drafts commercial proposals based on client intel.
9. **`email-draft`**: Composes emails grounded in the vault's context.

## 4. Automation & Integration Pipelines
The system utilizes continuous Python scripts running locally, often scheduled via Windows Task Scheduler.

- **`inbox_watcher.py`**: Monitors the `Inbox/` directory continuously. Automatically triggers the AI agent when `.txt`, `.md`, `.pdf`, `.m4a`, or `.mp4` files are dropped in.
- **`create_daily_standups.py`**: Scheduled daily at 7:00 AM to generate empty standup stubs for the team.
- **`sync_people.py`**: Automatically extracts and syncs internal team profiles based on mentions in meeting notes.
- **App Connectors (`sync/ingest_slack.py` & `sync/ingest_gmail.py`)**: Pulls Slack channel history and Gmail threads every 15 minutes, formatting them safely into the `Inputs/` directory.
- **`transcribe_only.py`**: Uses `faster-whisper` for local, offline transcription of meeting audio.

## 5. Strict AI Operational Guidelines (The Manual)
To ensure the vault remains machine-readable, the AI must adhere to non-negotiable standards defined in `_AGENT_MANUAL.md`:

1. **"For Future AI" Preamble**: Every note must begin with a 2-3 sentence plain English summary.
2. **Self-Contained Context**: Notes must not rely on external undocumented assumptions.
3. **Rich Frontmatter**: Every note requires strict YAML metadata: `type`, `date`, `topic`, `tags` (e.g., Active, Enterprise, LEADX), `related-people`, `related-projects`, and `sources`.
4. **Mandatory Wikilinks**: Every person, company, product, or decision referenced must be wrapped in `[[wikilinks]]`.
5. **Source Preservation**: External data (from Slack/Email) must be preserved verbatim. The source must be explicitly tagged.
6. **Recency Markers**: When stating facts or metrics, the AI must attach the date.
7. **Anti-Fabrication**: The AI is strictly forbidden from hallucinating customer details or competitor data. Unknowns must be marked as "TBD".
