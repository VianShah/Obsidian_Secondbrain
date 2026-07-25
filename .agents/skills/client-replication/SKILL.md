---
name: client-replication
description: Analyzes an existing client's files to generate lookalike client profiles and outreach sequences (LinkedIn & Email).
---

# /client-replication
## Purpose
To systematically replicate success with an existing client (like "OneCard") by analyzing their project files, understanding the value delivered, and generating targeted outreach campaigns for similar prospective clients.

## Process
When invoked on a client's files (e.g., from the Inbox or Customer_Intel), the agent must:
1. **Analyze the Client:** Read the provided files to extract:
   - The core problem solved for the client.
   - The specific solution/product provided by Predixion AI.
   - Key metrics, ROI, or success markers.
2. **Define the Lookalike ICP:** Based on the client, define the Ideal Customer Profile for similar targets (industry, company size, decision-maker roles).
3. **Generate LinkedIn Outreach:** 
   - A short, punchy connection request (under 300 characters).
   - A follow-up message referencing the success with the existing client.
4. **Generate Email Sequence:**
   - **Email 1 (Cold):** Catchy subject line, referencing the lookalike client (if appropriate), outlining the value prop.
   - **Email 2 (Follow-up):** Adding value or sharing a quick insight.
   - **Email 3 (Break-up):** Low-pressure closing.
5. **Output Generation:** Save the resulting analysis and outreach sequences as a new note in `2_Business_Ops/2.1_Customer_Intel/` (e.g., `[Client Name] Lookalike Campaign.md`), following all Vault rules (frontmatter, "For future AI" preamble, etc.).

## Tone and Style
- Communication should be concise, professional, and slightly informal (Vaibhav's style).
- No fluff. Focus on value and proven results.
