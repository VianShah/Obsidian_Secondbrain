# Scripts/sync_people.py
import os
import re
from datetime import datetime
import yaml

VAULT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
MEETINGS_DIR = os.path.join(VAULT_ROOT, "2_Business_Ops", "2.5_Meetings")
PEOPLE_DIR = os.path.join(VAULT_ROOT, "1_Team_Ops", "1.2_Team_Directory")

# Create People directory if it doesn't exist
os.makedirs(PEOPLE_DIR, exist_ok=True)

# Helper to clean up wikilink names
def clean_name(name_str):
    name_str = name_str.strip()
    if name_str.startswith("[[") and name_str.endswith("]]"):
        name_str = name_str[2:-2]
    # Handle aliases like [[Name|Alias]]
    if "|" in name_str:
        name_str = name_str.split("|")[0]
    return name_str.strip()

# Helper to normalize company names
def normalize_company(company_str):
    company_str = company_str.strip()
    company_lower = company_str.lower()
    if company_lower in ["internal", "predixion", "predixion ai", "predixionai"]:
        return "Predixion AI"
    elif "bajaj" in company_lower:
        return "Bajaj Finserv"
    elif "escorts" in company_lower or "kubota" in company_lower:
        return "Escorts Kubota"
    elif "hdfc" in company_lower:
        return "HDFC"
    elif "onecard" in company_lower or "fpl" in company_lower:
        return "OneCard"
    elif "upgrad" in company_lower:
        return "upGrad UGSOT"
    elif "aspire" in company_lower:
        return "Aspire Finance"
    elif "seeds" in company_lower:
        return "Seeds Fincap"
    elif "svasti" in company_lower:
        return "Svasti MF"
    elif "mpokket" in company_lower:
        return "mPokket"
    elif "lighthouse" in company_lower:
        return "Lighthouse Learning"
    elif "rapidloans" in company_lower:
        return "RapidLoans"
    elif "englishyaari" in company_lower:
        return "EnglishYaari"
    return company_str

# Heuristic to infer company from file name
def infer_company_from_filename(filename):
    fn_lower = filename.lower()
    for keyword in ["bajaj", "escorts", "kubota", "hdfc", "onecard", "fpl", "upgrad", "aspire", "seeds", "svasti", "mpokket", "lighthouse", "rapidloans", "englishyaari"]:
        if keyword in fn_lower:
            return normalize_company(keyword)
    if "internal" in fn_lower:
        return "Predixion AI"
    return "TBD"

# Parse person info from meeting note attendee line
def parse_attendee_line(line, default_company="TBD"):
    line_clean = line.strip().lstrip("-*").strip()
    names_brackets = re.findall(r"\[\[(.*?)\]\]", line_clean)
    if not names_brackets:
        return []
    
    # Remove name brackets from the rest of the line
    rest = line_clean
    for nb in names_brackets:
        rest = rest.replace(f"[[{nb}]]", "")
        
    rest = rest.strip()
    rest = re.sub(r"^[\s/&,]+", "", rest) # clean leading separators
    rest = re.sub(r"^[-\s]+", "", rest)
    rest = re.sub(r"[-\s]+$", "", rest)
    
    role = "TBD"
    company = default_company
    
    if rest:
        # Split by whitespace-dash-whitespace
        parts = [p.strip() for p in re.split(r"\s+-\s+", rest) if p.strip()]
        if parts:
            role_part = parts[0]
            # Try comma separation within role_part (e.g., Co-founder, Predixion AI)
            if "," in role_part:
                sub_parts = [sp.strip() for sp in role_part.split(",") if sp.strip()]
                role = sub_parts[0]
                if len(sub_parts) > 1:
                    company = normalize_company(sub_parts[1])
            else:
                # Try to extract company from parentheses in role (e.g. Risk VP (HDFC))
                company_match = re.search(r"\((.*?)\)", role_part)
                if company_match:
                    company = normalize_company(company_match.group(1))
                    role = re.sub(r"\(.*?\)", "", role_part).strip()
                else:
                    role = role_part
            
            # If we still have default company and there are more parts
            if len(parts) > 1 and company == default_company:
                potential_company = parts[1]
                if potential_company.lower() not in ["present", "absent", "attended", "apology"]:
                    company = normalize_company(potential_company)

    results = []
    for nb in names_brackets:
        name = clean_name(nb)
        
        # Determine if name has parenthesized company context (e.g. Rohan (HDFC))
        c_val = company
        name_company_match = re.search(r"\((.*?)\)", name)
        if name_company_match:
            c_val = normalize_company(name_company_match.group(1))
            name = re.sub(r"\(.*?\)", "", name).strip()
            
        results.append({
            "name": name,
            "role": role,
            "company": c_val
        })
    return results

def sync():
    people_data = {}
    
    print(f"Scanning meeting notes in: {MEETINGS_DIR}")
    for file_name in os.listdir(MEETINGS_DIR):
        if not file_name.endswith(".md"):
            continue
            
        file_path = os.path.join(MEETINGS_DIR, file_name)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            print(f"Error reading {file_name}: {e}")
            continue
            
        # Parse YAML frontmatter
        frontmatter = {}
        fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
        if fm_match:
            try:
                frontmatter = yaml.safe_load(fm_match.group(1))
            except Exception as yaml_err:
                print(f"YAML parse error in {file_name}: {yaml_err}")
                
        meeting_date = frontmatter.get("date", "2026-07-10")
        if isinstance(meeting_date, datetime):
            meeting_date = meeting_date.strftime("%Y-%m-%d")
        else:
            meeting_date = str(meeting_date).strip()
            
        # Determine fallback company name
        client_name = frontmatter.get("client", "TBD")
        client_name = clean_name(str(client_name))
        if client_name == "TBD":
            client_name = infer_company_from_filename(file_name)
            
        # Parse attendees from frontmatter
        fm_attendees = frontmatter.get("attendees", "")
        if fm_attendees:
            # e.g., "[[Vian]], [[Rohan (HDFC)]]"
            matches = re.findall(r"\[\[(.*?)\]\]", str(fm_attendees))
            for name_in_fm in matches:
                name_clean = clean_name(name_in_fm)
                
                # Split if the name is composite like "Vaibhav & Julie"
                names_to_add = []
                if " & " in name_clean:
                    names_to_add = [n.strip() for n in name_clean.split("&")]
                elif " and " in name_clean:
                    names_to_add = [n.strip() for n in name_clean.split("and")]
                else:
                    names_to_add = [name_clean]
                    
                for n in names_to_add:
                    company_val = "TBD"
                    # If name contains parenthesis
                    name_comp_match = re.search(r"\((.*?)\)", n)
                    if name_comp_match:
                        company_val = normalize_company(name_comp_match.group(1))
                        n = re.sub(r"\(.*?\)", "", n).strip()
                    elif client_name != "TBD":
                        company_val = normalize_company(client_name)
                        
                    if n not in people_data:
                        people_data[n] = {"role": "TBD", "company": company_val, "updated": meeting_date}
                    else:
                        if meeting_date > people_data[n]["updated"]:
                            people_data[n]["updated"] = meeting_date
                        if people_data[n]["company"] == "TBD" and company_val != "TBD":
                            people_data[n]["company"] = company_val
                            
        # Parse attendees from the Markdown body (## Attendees section)
        lines = content.split("\n")
        in_attendees_section = False
        for line in lines:
            if line.startswith("## Attendees"):
                in_attendees_section = True
                continue
            elif line.startswith("##") and in_attendees_section:
                in_attendees_section = False
                break
                
            if in_attendees_section and line.strip().startswith(("-", "*")):
                parsed_list = parse_attendee_line(line, default_company=normalize_company(client_name))
                for parsed in parsed_list:
                    p_name = parsed["name"]
                    p_role = parsed["role"]
                    p_company = parsed["company"]
                    
                    if p_name not in people_data:
                        people_data[p_name] = {"role": p_role, "company": p_company, "updated": meeting_date}
                    else:
                        if meeting_date > people_data[p_name]["updated"]:
                            people_data[p_name]["updated"] = meeting_date
                        if p_role != "TBD" and people_data[p_name]["role"] == "TBD":
                            people_data[p_name]["role"] = p_role
                        if p_company != "TBD" and people_data[p_name]["company"] == "TBD":
                            people_data[p_name]["company"] = p_company

    INTERNAL_TEAM_MEMBERS = ["Vian", "Vaibhav Goyal", "Julie", "Robert"]

    # Create/update person files in People/ directory
    for name, data in people_data.items():
        if not name or name == "TBD":
            continue
            
        # Restrict to internal team members only
        if data["company"] != "Predixion AI" and name not in INTERNAL_TEAM_MEMBERS:
            continue
            
        file_path = os.path.join(PEOPLE_DIR, f"{name}.md")
        
        # Default frontmatter template
        fm_to_write = {
            "type": "person",
            "role": data["role"],
            "company": data["company"],
            "tags": [],
            "updated": data["updated"]
        }
        
        existing_body = ""
        # If file already exists, load existing frontmatter to avoid overwriting manually edited details
        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    existing_content = f.read()
                ex_fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)", existing_content, re.DOTALL)
                if ex_fm_match:
                    existing_body = ex_fm_match.group(2).strip()
                    ex_fm = yaml.safe_load(ex_fm_match.group(1))
                    if isinstance(ex_fm, dict):
                        # Merge frontmatter
                        for k, v in ex_fm.items():
                            if k in ["role", "company"] and v and v != "TBD":
                                fm_to_write[k] = v
                            elif k == "updated":
                                # Keep the most recent updated date
                                if v and str(v) > fm_to_write["updated"]:
                                    fm_to_write["updated"] = str(v)
                            elif k not in fm_to_write:
                                fm_to_write[k] = v
                else:
                    existing_body = existing_content
            except Exception as e:
                print(f"Error reading existing profile for {name}: {e}")

        # Hardcode internal people
        if name in ["Vian", "Vaibhav Goyal", "Julie", "Robert"]:
            fm_to_write["company"] = "Predixion AI"
            if name == "Vian":
                fm_to_write["role"] = "Founder"
            elif name == "Vaibhav Goyal":
                fm_to_write["role"] = "Co-founder"
            elif name in ["Julie", "Robert"] and fm_to_write["role"] in ["TBD", "Internal"]:
                fm_to_write["role"] = "Internal"
        else:
            # Ensure role/company normalization
            if fm_to_write["company"] != "TBD":
                fm_to_write["company"] = normalize_company(fm_to_write["company"])
                
        # Format the file with clean YAML
        yaml_content = yaml.dump(fm_to_write, default_flow_style=False, sort_keys=False)
        
        if not existing_body:
            body = f"""# {name}

## 📋 Active Tasks
```dataview
TASK 
WHERE !completed AND contains(text, "{name}")
```

## 🚀 Active Projects
```dataview
TABLE status, due_date
FROM "1_Team_Ops/1.3_Active_Projects"
WHERE contains(owner, "{name}") OR contains(team, "{name}")
```

## 🤝 Working With
```dataview
TABLE team AS "Collaborators", owner AS "Project Lead"
FROM "1_Team_Ops/1.3_Active_Projects"
WHERE contains(owner, "{name}") OR contains(team, "{name}")
```

## 🎙️ Recent Standups
```dataview
TABLE date
FROM "1_Team_Ops/1.1_Daily_Standups"
WHERE contains(file.name, "{name}") OR contains(owner, "{name}")
SORT date DESC
LIMIT 5
```
"""
        else:
            body = f"{existing_body}\n"
        
        # Write to file
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(f"---\n{yaml_content}---\n{body}")
            print(f"Synced person: {name} ({fm_to_write['role']} at {fm_to_write['company']})")
        except Exception as e:
            print(f"Error writing profile for {name}: {e}")

if __name__ == "__main__":
    sync()
