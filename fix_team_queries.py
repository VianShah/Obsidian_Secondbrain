import os
import glob

directory = r"c:\Users\Vian C S SHAH\Desktop\Obsidian\1_Team_Ops\1.2_Team_Directory"
files = glob.glob(os.path.join(directory, "*.md"))

for filepath in files:
    filename = os.path.basename(filepath)
    name = filename.replace(".md", "")
    
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Replace tasks
    content = content.replace(f'contains(text, "{name}")', f'contains(string(text), this.file.name)')
    
    # Replace Active Projects and Working With
    content = content.replace(f'contains(owner, "{name}") OR contains(team, "{name}")', 
                              f'contains(string(owner), this.file.name) OR contains(string(team), this.file.name)')
                              
    # Replace Recent Standups
    content = content.replace(f'contains(file.name, "{name}") OR contains(owner, "{name}")',
                              f'contains(file.name, this.file.name) OR contains(string(owner), this.file.name)')
                              
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
        
print(f"Updated {len(files)} team profiles.")
