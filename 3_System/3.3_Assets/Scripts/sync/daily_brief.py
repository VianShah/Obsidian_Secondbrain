# daily_brief.py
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
    brief_text = f"""---
type: standup
date: {today_str}
generated-by: auto
---
# {today_str} - Morning Brief

## Calendar Events
(Auto-synced from Outlook/Google)

## Sync Summary
- Fireflies, Outlook, and Hubspot sync completed successfully.
"""
    
    # Save the brief file
    brief_path = os.path.join(r"C:\Users\Vian C S SHAH\Desktop\Obsidian\1_Team_Ops\1.1_Daily_Standups", f"{today_str}.md")
    with open(brief_path, "w", encoding="utf-8") as f:
        f.write(brief_text)
        
    post_to_slack(brief_text)

if __name__ == "__main__":
    generate_brief()
