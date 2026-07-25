---
type: person
role: 
company: 
email: 
phone: 
---
# {{title}}

## 📋 Active Tasks
```dataview
TASK 
WHERE !completed AND contains(text, "{{title}}")
```

## 🚀 Active Projects
```dataview
TABLE status, due_date
FROM "1_Team_Ops/1.3_Active_Projects"
WHERE contains(owner, "{{title}}") OR contains(team, "{{title}}")
```

## 🤝 Working With
```dataview
TABLE team AS "Collaborators", owner AS "Project Lead"
FROM "1_Team_Ops/1.3_Active_Projects"
WHERE contains(owner, "{{title}}") OR contains(team, "{{title}}")
```

## 🎙️ Recent Standups
```dataview
TABLE date
FROM "1_Team_Ops/1.1_Daily_Standups"
WHERE contains(file.name, "{{title}}") OR contains(owner, "{{title}}")
SORT date DESC
LIMIT 5
```
