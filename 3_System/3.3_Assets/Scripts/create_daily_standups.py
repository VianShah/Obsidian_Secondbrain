import os
from datetime import datetime

# VAULT_ROOT: 2 levels up from Scripts/ (Scripts -> 3.3_Assets -> 3_System -> vault root)
VAULT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STANDUPS_DIR = os.path.join(VAULT_ROOT, "1_Team_Ops", "1.1_Daily_Standups")
TEMPLATE_PATH = os.path.join(VAULT_ROOT, "3_System", "3.1_Templates", "Standup Note.md")
INTERNAL_TEAM = ["Vian", "Vaibhav Goyal", "Julie", "Robert"]

def create_standups():
    os.makedirs(STANDUPS_DIR, exist_ok=True)
    today_str = datetime.today().strftime('%Y-%m-%d')
    
    # Read template
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        template = f.read()
        
    for member in INTERNAL_TEAM:
        filename = f"{today_str} - {member}.md"
        filepath = os.path.join(STANDUPS_DIR, filename)
        
        if not os.path.exists(filepath):
            # Replace placeholders
            content = template.replace("{{date}}", today_str).replace("{{name}}", member)
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Created standup for {member}: {filename}")
        else:
            print(f"Standup already exists for {member}: {filename}")

if __name__ == "__main__":
    print(f"Running daily standup generation for {datetime.today().strftime('%Y-%m-%d')}...")
    create_standups()
