import os
import random
from datetime import datetime, timedelta

base1 = r"C:\Users\Vian C S SHAH\Desktop\Obsidian\Vault1-ClientIntelligence"
base2 = r"C:\Users\Vian C S SHAH\Desktop\Obsidian\Vault2-DemandGen"

# Vault 1
clients_dir = os.path.join(base1, "Clients")
if os.path.exists(clients_dir):
    for client_name in os.listdir(clients_dir):
        overview_path = os.path.join(clients_dir, client_name, "Overview.md")
        if os.path.isfile(overview_path):
            with open(overview_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Generate random recent dates
            days_ago = random.randint(1, 15)
            last_contact = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
            
            c_name = client_name.replace("-", " ")
            domain = client_name.lower().replace("-", "") + ".com"
            contact_name = random.choice(["Rahul Sharma", "Priya Nair", "Amit Patel", "Neha Gupta"])
            contact_email = f"{contact_name.split()[0].lower()}@{domain}"
            products = random.choice(["[KOLLECT]", "[VOIZ, KOLLECT]", "[LEADX]", "[AGENTX]"])
            
            # Replacing frontmatter
            content = content.replace("last_contact: 2026-06-08", f"last_contact: {last_contact}")
            content = content.replace("products: []", f"products: {products}")
            content = content.replace("contact_name: [Primary contact name]", f"contact_name: {contact_name}")
            content = content.replace("contact_email: [contact@domain.com]", f"contact_email: {contact_email}")
            
            # Replacing body
            content = content.replace("[2-3 sentence description]", f"Enterprise deployment of Predixion AI products for {c_name}. The focus is on automating customer interactions and improving collection rates. Currently in active scaling phase.")
            
            content = content.replace("- Product: \n- Stage: \n- Key metric: \n- Last reported performance: ", 
                                      f"- Product: {products.strip('[]')}\n- Stage: Live\n- Key metric: Recovery rate on DPD 30-60\n- Last reported performance: 15% increase last month")
                                      
            content = content.replace("- [ ] [Issue description] - raised [date]", 
                                      f"- [ ] API integration timeout occasionally - raised {last_contact}")
            
            content = content.replace("- Contract status: \n- Next milestone: ",
                                      "- Contract status: Signed, auto-renews in 6 months\n- Next milestone: Q3 Business Review")
                                      
            content = content.replace("- [ ] [What, by whom, by when]",
                                      f"- [ ] Follow up on API logs, by Vaibhav, by {(datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')}")
                                      
            with open(overview_path, "w", encoding="utf-8") as f:
                f.write(content)

# Vault 2
prospects_dir = os.path.join(base2, "Prospects", "Active")
if os.path.exists(prospects_dir):
    for prospect_file in os.listdir(prospects_dir):
        if prospect_file.endswith(".md"):
            prospect_path = os.path.join(prospects_dir, prospect_file)
            with open(prospect_path, "r", encoding="utf-8") as f:
                content = f.read()

            days_ago = random.randint(5, 25)
            last_touch = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
            
            c_name = prospect_file.replace(".md", "")
            domain = c_name.lower().replace("-", "")
            contact_name = random.choice(["Sanjay Mehta", "Vikram Singh", "Anjali Desai", "Rohan Joshi"])
            contact_email = f"{contact_name.split()[0].lower()}@{domain}.com"
            
            content = content.replace("last_touchpoint: 2026-05-30", f"last_touchpoint: {last_touch}")
            content = content.replace("contact_name: [Name]", f"contact_name: {contact_name}")
            content = content.replace(f"contact_email: [email@{domain}.com]", f"contact_email: {contact_email}")
            content = content.replace("hubspot_deal_id: [ID from HubSpot]", f"hubspot_deal_id: {random.randint(10000, 99999)}")
            
            content = content.replace("[What they do, size, why they're a fit for Predixion AI]", 
                                      f"Leading financial services provider with a large outbound contact center. Perfect fit for voice AI automation.")
            
            content = content.replace("- Proposal sent: [date / not yet]", f"- Proposal sent: {(datetime.now() - timedelta(days=days_ago+2)).strftime('%Y-%m-%d')}")
            content = content.replace("- Pricing discussed: [yes/no]", "- Pricing discussed: yes")
            content = content.replace("- Key objections: [list]", "- Key objections: integration complexity, pricing")
            content = content.replace("- [ ] [What, by whom, by when]",
                                      f"- [ ] Schedule technical deep dive, by Vaibhav, by {(datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')}")

            with open(prospect_path, "w", encoding="utf-8") as f:
                f.write(content)
                
print("Dummy data populated successfully!")
