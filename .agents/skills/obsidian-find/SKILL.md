---
name: obsidian-find
description: Triggers the agent to perform semantic and keyword searches across the entire Obsidian vault to retrieve business intelligence.
---
# /obsidian-find Skill

## Purpose
Act as an intelligent, vault-wide search engine for the Predixion AI Knowledge OS.

## Execution Steps
1. **Understand Query**: Determine what the user is looking for (e.g., "Find all objections about LEADX pricing" or "What did we decide about cloud architecture?").
2. **Execute Search**: Use the grep_search tool to search across the entire `C:\Users\Vian C S SHAH\Desktop\Obsidian\` directory. Do not narrow the search to specific folders unless the user explicitly asks you to.
3. **Read Context**: Use view_file to read the full context of the matches you find, regardless of which domain folder they live in.
4. **Synthesize**: Do not just list files. Give the user a clear, synthesized answer based on the data you found across all relevant files.
