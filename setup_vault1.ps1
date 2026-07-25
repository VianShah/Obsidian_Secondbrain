$base = "C:\Users\Vian C S SHAH\Desktop\Obsidian\Vault1-ClientIntelligence"

$clientTemplate = @"
---
client: 
products: []
status: Active
last_contact: 2026-06-08
contact_name: [Primary contact name]
contact_email: [contact@domain.com]
dormancy_threshold: 7
tags: [active]
---
# {{title}}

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
"@
Set-Content -Path "$base\_Templates\Client-Template.md" -Value $clientTemplate -Encoding UTF8

$dashboard = @"
# Vault 1 Dashboard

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
"@
Set-Content -Path "$base\Dashboard.md" -Value $dashboard -Encoding UTF8

$clients = @("Muthoot-Finance", "SMFG-India-Credit", "Snapmint", "Escorts-Kubota", "OneCard-FPL", "upGrad-UGSOT", "Aspire-Finance", "Seeds-Fincap", "Svasti-MF")

foreach ($c in $clients) {
    $cName = $c -replace "-", " "
    $clientOverview = $clientTemplate -replace "{{title}}", $cName -replace "client: ", "client: $cName"
    Set-Content -Path "$base\Clients\$c\Overview.md" -Value $clientOverview -Encoding UTF8
}

$products = @("VOIZ", "KOLLECT", "LEADX", "AGENTX")
foreach ($p in $products) {
    Set-Content -Path "$base\Products\$p.md" -Value "# $p`n" -Encoding UTF8
}

Set-Content -Path "$base\Issues-Tracker\Open-Issues.md" -Value "# Open Issues`n" -Encoding UTF8
