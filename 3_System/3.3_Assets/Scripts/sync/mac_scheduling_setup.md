# macOS Scheduling Setup for Predixion AI Vault

To enable the 15-minute background sync for Slack and Gmail on macOS, we use `crontab`.

## Step-by-Step Instructions

1. Open your terminal app on Mac.
2. Ensure you are in the vault root directory and have your python environment active.
3. Edit your cron jobs by running:
   ```bash
   crontab -e
   ```
4. Add the following lines to run the ingest scripts every 15 minutes. (Be sure to replace `/path/to/Obsidian` with the absolute path to your vault, and `/path/to/python` with the path to your python executable or virtual environment python).

   ```cron
   */15 * * * * cd "/path/to/Obsidian/3_System/3.3_Assets/Scripts/sync" && /path/to/python ingest_slack.py >> slack_cron.log 2>&1
   */15 * * * * cd "/path/to/Obsidian/3_System/3.3_Assets/Scripts/sync" && /path/to/python ingest_gmail.py >> gmail_cron.log 2>&1
   ```

5. Save and exit the editor (typically `Esc` then `:wq` in vim, or `Ctrl+O` then `Enter` in nano).

## Verifying it Works
Wait 15 minutes, or run the scripts manually once to ensure they work:
```bash
cd 3_System/3.3_Assets/Scripts/sync
python ingest_slack.py
python ingest_gmail.py
```
Check `Inputs/Slack_Log.md` and `Inputs/Email_Log.md` for new entries.
