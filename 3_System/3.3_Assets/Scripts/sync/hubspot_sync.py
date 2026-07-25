# hubspot_sync.py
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
