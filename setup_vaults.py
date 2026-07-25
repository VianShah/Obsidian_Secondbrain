import os

base1 = r"C:\Users\Vian C S SHAH\Desktop\Obsidian\Vault1-ClientIntelligence"
base2 = r"C:\Users\Vian C S SHAH\Desktop\Obsidian\Vault2-DemandGen"

client_template = """---
client: {title}
products: []
status: Active
last_contact: 2026-06-08
contact_name: [Primary contact name]
contact_email: [contact@domain.com]
dormancy_threshold: 7
tags: [active]
---
# {title}

## Overview
[2-3 sentence description]

## Deployment Status
- Product: 
- Stage: 
- Key metric: 
- Last reported performance: 

## Open Issues
- [ ] [Issue description] - raised [date]

## Commercial
- Contract status: 
- Next milestone: 

## Call Log
<!-- fireflies_sync.py appends here -->

## Email Log
<!-- outlook_sync.py appends here -->

## Next Action
- [ ] [What, by whom, by when]
"""

dashboard1 = """# Vault 1 Dashboard

## Query 1 — All Active Clients with Last Contact Date:
```dataview
TABLE last_contact, status, products
FROM "Clients"
WHERE status = "Active"
SORT last_contact ASC
```

## Query 2 — Dormancy Alert (no contact in 7+ days):
```dataview
TABLE last_contact, contact_name
FROM "Clients"
WHERE date(today) - date(last_contact) > dur(7 days)
SORT last_contact ASC
```

## Query 3 — All Open Issues:
```dataview
TASK
FROM "Clients"
WHERE !completed
GROUP BY file.link
```
"""

with open(os.path.join(base1, "_Templates", "Client-Template.md"), "w", encoding="utf-8") as f:
    f.write(client_template.replace("{title}", "{{title}}"))

with open(os.path.join(base1, "Dashboard.md"), "w", encoding="utf-8") as f:
    f.write(dashboard1)

clients = ["Muthoot-Finance", "SMFG-India-Credit", "Snapmint", "Escorts-Kubota", "OneCard-FPL", "upGrad-UGSOT", "Aspire-Finance", "Seeds-Fincap", "Svasti-MF"]
for c in clients:
    title = c.replace("-", " ")
    path = os.path.join(base1, "Clients", c, "Overview.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(client_template.replace("{title}", title))

products = ["VOIZ", "KOLLECT", "LEADX", "AGENTX"]
for p in products:
    path = os.path.join(base1, "Products", f"{p}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {p}\n")

with open(os.path.join(base1, "Issues-Tracker", "Open-Issues.md"), "w", encoding="utf-8") as f:
    f.write("# Open Issues\n")

prospect_template = """---
company: {title}
contact_name: [Name]
contact_email: [email@{domain}.com]
segment: BFSI
product_fit: [VOIZ, KOLLECT]
stage: Engaged
last_touchpoint: 2026-05-30
last_touchpoint_channel: Email
hubspot_deal_id: [ID from HubSpot]
dormancy_threshold: 14
tags: [BFSI, lending, active-prospect]
---
# {title}

## Company Context
[What they do, size, why they're a fit for Predixion AI]

## Conversation Stage
Current stage: Engaged
Stage history: Cold -> Engaged (date)

## Touchpoint Log
<!-- fireflies_sync.py and hubspot_sync.py append here -->

## Proposal / Commercial
- Proposal sent: [date / not yet]
- Pricing discussed: [yes/no]
- Key objections: [list]

## Next Action
- [ ] [What, by whom, by when]
"""

dashboard2 = """# Pipeline Dashboard

## Query 1 — Full Pipeline by Stage:
```dataview
TABLE stage, last_touchpoint, product_fit, contact_name
FROM "Prospects/Active"
SORT stage ASC, last_touchpoint ASC
```

## Query 2 — Dormancy Alert (no touchpoint in 14+ days):
```dataview
TABLE last_touchpoint, stage, contact_name
FROM "Prospects/Active"
WHERE date(today) - date(last_touchpoint) > dur(14 days)
SORT last_touchpoint ASC
```

## Query 3 — Prospects by Product Fit:
```dataview
TABLE company, stage, last_touchpoint
FROM "Prospects/Active"
WHERE contains(product_fit, "KOLLECT")
SORT last_touchpoint DESC
```
"""

with open(os.path.join(base2, "_Templates", "Prospect-Template.md"), "w", encoding="utf-8") as f:
    f.write(prospect_template.replace("{title}", "{{title}}").replace("{domain}", "domain"))

with open(os.path.join(base2, "Pipeline-Dashboard.md"), "w", encoding="utf-8") as f:
    f.write(dashboard2)

prospects = ["mPokket", "Lighthouse-Learning", "RapidLoans", "EnglishYaari"]
for p in prospects:
    title = p.replace("-", " ")
    domain = p.lower().replace("-", "")
    path = os.path.join(base2, "Prospects", "Active", f"{p}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(prospect_template.replace("{title}", title).replace("{domain}", domain))

print("Setup complete")
