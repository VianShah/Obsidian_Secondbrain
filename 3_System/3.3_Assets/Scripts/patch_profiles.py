import os, yaml, re

PEOPLE_DIR = r'C:\Users\Vian C S SHAH\Desktop\Obsidian\1_Team_Ops\1.2_Team_Directory'

DATAVIEW_TEMPLATE = '''## 📋 Active Tasks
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
'''

for fname in os.listdir(PEOPLE_DIR):
    if not fname.endswith('.md'):
        continue
    name = fname.replace('.md', '')
    fpath = os.path.join(PEOPLE_DIR, fname)
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()
    fm_match = re.match(r'^(---\s*\n.*?\n---\s*\n)', content, re.DOTALL)
    if fm_match:
        fm_block = fm_match.group(1)
        new_body = f'# {name}\n\n' + DATAVIEW_TEMPLATE.format(name=name)
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(fm_block + new_body)
        print(f'Updated profile: {name}')

print('Done.')
