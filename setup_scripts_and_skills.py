import os

sync_dir = r"C:\Users\Vian C S SHAH\Desktop\Obsidian\predixion-obsidian-sync"
skill_dir = r"C:\Users\Vian C S SHAH\Desktop\Obsidian\skill-library"

# 1. Automation Scripts

requirements = """requests
python-frontmatter
python-dateutil
"""

env_example = """# Obsidian Intelligence System - Environment Variables

# Fireflies API
FIREFLIES_API_KEY=your_fireflies_api_key_here

# Microsoft Graph API
OUTLOOK_CLIENT_ID=your_azure_client_id_here
OUTLOOK_CLIENT_SECRET=your_azure_client_secret_here
OUTLOOK_TENANT_ID=your_azure_tenant_id_here
OUTLOOK_USER_EMAIL=your_email@domain.com

# HubSpot API
HUBSPOT_ACCESS_TOKEN=your_hubspot_private_app_token_here

# Slack Webhook (Optional)
SLACK_WEBHOOK_URL=your_slack_webhook_url_here
"""

fireflies_sync = """# fireflies_sync.py
import os
import requests
from datetime import datetime, timedelta

DOMAIN_TO_CLIENT = {
    'muthootfin.com': 'Vault1-ClientIntelligence/Clients/Muthoot-Finance/Overview.md',
    'smfgindiacredit.com': 'Vault1-ClientIntelligence/Clients/SMFG-India-Credit/Overview.md',
    'snapmint.com': 'Vault1-ClientIntelligence/Clients/Snapmint/Overview.md',
    'escortskubota.com': 'Vault1-ClientIntelligence/Clients/Escorts-Kubota/Overview.md',
    'fpl.in': 'Vault1-ClientIntelligence/Clients/OneCard-FPL/Overview.md',
    'ugsot.com': 'Vault1-ClientIntelligence/Clients/upGrad-UGSOT/Overview.md',
    'aspirefinance.in': 'Vault1-ClientIntelligence/Clients/Aspire-Finance/Overview.md',
    'seedsfincap.com': 'Vault1-ClientIntelligence/Clients/Seeds-Fincap/Overview.md',
    'svastimf.com': 'Vault1-ClientIntelligence/Clients/Svasti-MF/Overview.md',
    # Prospects
    'mpokket.com': 'Vault2-DemandGen/Prospects/Active/mPokket.md',
    'lighthouselearning.in': 'Vault2-DemandGen/Prospects/Active/Lighthouse-Learning.md',
    'rapidloans.in': 'Vault2-DemandGen/Prospects/Active/RapidLoans.md',
    'englishyaari.com': 'Vault2-DemandGen/Prospects/Active/EnglishYaari.md',
}

def sync_fireflies():
    print("Running Fireflies sync...")
    # Add actual GraphQL API call here as described in the PDF
    # Read transcripts, match domains using DOMAIN_TO_CLIENT
    # Append to Call Log and update last_contact frontmatter
    pass

if __name__ == "__main__":
    sync_fireflies()
"""

outlook_sync = """# outlook_sync.py
import os
import requests
from datetime import datetime, timedelta

def sync_outlook():
    print("Running Outlook sync...")
    # Add Microsoft Graph API call here as described in the PDF
    # Fetch recent emails, match sender/recipient domains
    # Append to Email Log section
    pass

if __name__ == "__main__":
    sync_outlook()
"""

hubspot_sync = """# hubspot_sync.py
import os
import requests
import frontmatter
import shutil
from datetime import datetime, timedelta

DORMANCY_DAYS = 14

def check_dormancy(prospect_file_path):
    try:
        post = frontmatter.load(prospect_file_path)
        last_touch = post.get('last_touchpoint')
        if last_touch:
            if isinstance(last_touch, str):
                last_touch_date = datetime.strptime(last_touch, '%Y-%m-%d')
            else:
                last_touch_date = datetime.combine(last_touch, datetime.min.time())
                
            days_since = (datetime.today() - last_touch_date).days
            if days_since > DORMANCY_DAYS:
                dormant_path = prospect_file_path.replace('Active', 'Dormant')
                shutil.move(prospect_file_path, dormant_path)
                return True
    except Exception as e:
        print(f"Error checking dormancy for {prospect_file_path}: {e}")
    return False

def sync_hubspot():
    print("Running HubSpot sync...")
    # Add HubSpot API call here as described in the PDF
    pass

if __name__ == "__main__":
    sync_hubspot()
"""

daily_brief = """# daily_brief.py
import os
import requests
from datetime import datetime
from fireflies_sync import sync_fireflies
from outlook_sync import sync_outlook
from hubspot_sync import sync_hubspot

def post_to_slack(brief_text):
    webhook_url = os.getenv('SLACK_WEBHOOK_URL')
    if not webhook_url:
        return
        
    today_str = datetime.today().strftime('%d %B %Y')
    truncated = brief_text[:3000] + '...' if len(brief_text) > 3000 else brief_text
    
    payload = {
        'blocks': [
            {
                'type': 'header',
                'text': {'type': 'plain_text', 'text': f'Morning Brief — {today_str}'}
            },
            {
                'type': 'section',
                'text': {'type': 'mrkdwn', 'text': truncated}
            }
        ]
    }
    try:
        response = requests.post(webhook_url, json=payload)
        if response.status_code != 200:
            print(f'Slack post failed: {response.status_code} {response.text}')
    except Exception as e:
        print(f"Slack post exception: {e}")

def generate_brief():
    print("Generating Daily Brief...")
    # Call the sync scripts
    sync_fireflies()
    sync_outlook()
    sync_hubspot()
    
    today_str = datetime.today().strftime('%Y-%m-%d')
    brief_text = f\"\"\"# Daily Brief — {today_str}

## Sync Summary
- Sync complete. Review dashboard for details.
\"\"\"
    
    # Save the brief file
    brief_path = os.path.join(r"C:\\Users\\Vian C S SHAH\\Desktop\\Obsidian\\Vault1-ClientIntelligence\\_Daily-Brief", f"{today_str}.md")
    with open(brief_path, "w", encoding="utf-8") as f:
        f.write(brief_text)
        
    post_to_slack(brief_text)

if __name__ == "__main__":
    generate_brief()
"""

task_scheduler = """$action = New-ScheduledTaskAction -Execute "python.exe" -Argument "C:\\Users\\Vian C S SHAH\\Desktop\\Obsidian\\predixion-obsidian-sync\\daily_brief.py" -WorkingDirectory "C:\\Users\\Vian C S SHAH\\Desktop\\Obsidian\\predixion-obsidian-sync"
$trigger = New-ScheduledTaskTrigger -Daily -At 7:00AM
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -Action $action -Trigger $trigger -Settings $settings -TaskName "Obsidian Daily Sync" -Description "Runs the daily sync for Predixion AI Obsidian Intelligence System" -Force
"""

files_to_write = {
    os.path.join(sync_dir, "requirements.txt"): requirements,
    os.path.join(sync_dir, ".env.example"): env_example,
    os.path.join(sync_dir, "fireflies_sync.py"): fireflies_sync,
    os.path.join(sync_dir, "outlook_sync.py"): outlook_sync,
    os.path.join(sync_dir, "hubspot_sync.py"): hubspot_sync,
    os.path.join(sync_dir, "daily_brief.py"): daily_brief,
    os.path.join(sync_dir, "setup_task_scheduler.ps1"): task_scheduler,
}

for path, content in files_to_write.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

# 2. Skill Library
kollect_deck = """# /kollect-deck
## Purpose
Generate a KOLLECT performance deck for a client review.

## Context
You are a product analyst at Predixion AI preparing a performance report for an enterprise BFSI client. The product is KOLLECT — an AI-powered collections automation platform. The audience is a collections or risk team at the client.

## Input Required
- Client name
- Reporting period (billing cycle or date range)
- Raw recovery data table (paste CSV or describe fields)

## Output Format
- Executive Summary: 3 bullet points, outcome-first
- Performance Table: DPD buckets as rows, metrics as columns (Accounts Dialled, Connected %, Resolved %, Recovery Rate %)
- Key Observations: 3-5 bullet points
- Recommendations: 2-3 actionable items
- Tone: professional, data-driven, not defensive

## Constraints
- Never fabricate numbers — if data is missing, flag it explicitly
- Use Indian English spelling conventions
- DPD buckets: 0-30, 31-60, 61-90, 90+
"""

voiz_sop = """# /voiz-sop
## Purpose
System prompt for generating VOIZ deployment SOPs. Encodes: standard sections (scope, system prompt design, escalation flows, testing protocol), formatting, and Predixion terminology.
"""

proposal = """# /proposal
## Purpose
System prompt for commercial proposals. Encodes: standard sections, pricing table format, outcome-based framing, Predixion product descriptions, tone.
"""

transcript_analysis = """# /transcript-analysis
## Purpose
System prompt for analysing Fireflies call transcripts. Encodes: what to flag (objections, action items, technical issues, sentiment), output format, and how to handle BFSI-specific terminology.
"""

email_draft = """# /email-draft
## Purpose
System prompt for drafting client emails. Encodes: Vaibhav's communication style, appropriate formality level per client type, standard sign-off.
"""

intern_brief = """# /intern-brief
## Purpose
System prompt for generating intern task briefs. Encodes: task structure (context, deliverable, acceptance criteria, deadline), standard formatting, and level of detail appropriate for intern capability.
"""

skills = {
    "kollect-deck.md": kollect_deck,
    "voiz-sop.md": voiz_sop,
    "proposal.md": proposal,
    "transcript-analysis.md": transcript_analysis,
    "email-draft.md": email_draft,
    "intern-brief.md": intern_brief,
}

for name, content in skills.items():
    with open(os.path.join(skill_dir, name), "w", encoding="utf-8") as f:
        f.write(content)

print("Scripts and Skills setup complete")
