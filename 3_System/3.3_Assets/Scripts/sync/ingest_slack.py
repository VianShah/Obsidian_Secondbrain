"""
ingest_slack.py
---------------
Standalone Slack ingestion script for the Obsidian App Connectors system.

Usage:
    python ingest_slack.py

Auth:   SLACK_USER_TOKEN in .env (xoxp-... or xoxb-...)
Output: Inputs/Slack_Log.md in the Obsidian vault
Files:  Inputs/Attachments/Slack/ in the Obsidian vault
"""

import os
import sys
import time
from datetime import datetime, timezone, timedelta
import requests
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Load shared module from same directory
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(__file__))
from process_ingest import (
    setup_logging,
    summarise_with_llm,
    prepend_to_log,
    download_file,
    format_attachment_links,
    load_sync_state,
    save_sync_state,
    VAULT_ROOT,
)

# ---------------------------------------------------------------------------
# Load env
# ---------------------------------------------------------------------------
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

SLACK_TOKEN    = os.getenv("SLACK_USER_TOKEN", "")
SLACK_CHANNELS = os.getenv("SLACK_CHANNELS", "")  # Comma-separated, empty = all public

ATTACH_DIR = os.path.join(VAULT_ROOT, "Inputs", "Attachments", "Slack")

# ---------------------------------------------------------------------------
# Slack API helpers
# ---------------------------------------------------------------------------

def slack_get(logger, endpoint: str, params: dict) -> dict | None:
    """
    Makes a GET request to the Slack Web API with retry on 429.
    Returns the parsed JSON dict or None on failure.
    """
    url = f"https://slack.com/api/{endpoint}"
    headers = {"Authorization": f"Bearer {SLACK_TOKEN}"}

    for attempt in range(3):
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=15)
            if resp.status_code == 429:
                retry_after = int(resp.headers.get("Retry-After", 5))
                logger.warning(f"Rate limited by Slack. Waiting {retry_after}s before retry...")
                time.sleep(retry_after)
                continue
            resp.raise_for_status()
            data = resp.json()
            if not data.get("ok"):
                logger.error(f"Slack API error on {endpoint}: {data.get('error', 'unknown')}")
                return None
            return data
        except requests.RequestException as e:
            logger.error(f"Network error calling Slack {endpoint}: {e}")
            if attempt < 2:
                time.sleep(3)
    return None


def build_user_cache(logger) -> dict:
    """
    Fetches all workspace users in a SINGLE paginated call sequence.
    Returns {user_id: display_name} dict.
    Avoids per-message users.info calls that hit Tier-4 rate limits.
    """
    cache = {}
    cursor = None
    page = 0

    while True:
        params = {"limit": 200}
        if cursor:
            params["cursor"] = cursor

        data = slack_get(logger, "users.list", params)
        if not data:
            break

        for member in data.get("members", []):
            uid  = member.get("id", "")
            name = (
                member.get("profile", {}).get("display_name")
                or member.get("profile", {}).get("real_name")
                or member.get("name", uid)
            )
            cache[uid] = name

        cursor = data.get("response_metadata", {}).get("next_cursor", "")
        page += 1
        if not cursor:
            break

    logger.info(f"User cache built: {len(cache)} users loaded in {page} page(s).")
    return cache


def get_channel_list(logger) -> list[dict]:
    """Returns a list of {id, name} dicts for public channels."""
    channels = []
    cursor = None
    filter_names = set(
        c.strip().lstrip("#") for c in SLACK_CHANNELS.split(",") if c.strip()
    )

    while True:
        params = {"types": "public_channel,private_channel", "limit": 200, "exclude_archived": True}
        if cursor:
            params["cursor"] = cursor

        data = slack_get(logger, "conversations.list", params)
        if not data:
            break

        for ch in data.get("channels", []):
            name = ch.get("name", "")
            # If SLACK_CHANNELS is set, only include configured channels
            if filter_names and name not in filter_names:
                continue
            channels.append({"id": ch["id"], "name": name})

        cursor = data.get("response_metadata", {}).get("next_cursor", "")
        if not cursor:
            break

    logger.info(f"Found {len(channels)} channel(s) to sync.")
    return channels


def format_ts(slack_ts: str) -> str:
    """Converts a Slack timestamp float-string to human-readable time."""
    try:
        dt = datetime.fromtimestamp(float(slack_ts), tz=timezone.utc)
        # Display in IST (UTC+5:30)
        ist = dt + timedelta(hours=5, minutes=30)
        return ist.strftime("%Y-%m-%d %H:%M IST")
    except Exception:
        return slack_ts


def build_msg_block(msg: dict, channel_name: str, user_cache: dict, replies: list = None) -> str:
    """
    Formats a single message or thread into a [MSG_START]...[MSG_END] block.
    If `replies` is provided, the thread body includes all replies concatenated.
    """
    uid      = msg.get("user", "unknown")
    sender   = user_cache.get(uid, uid)
    ts_human = format_ts(msg.get("ts", ""))
    body     = msg.get("text", "(no text)")

    lines = [
        f"[MSG_START] Sender: {sender} | Channel: #{channel_name} | Time: {ts_human}",
        body,
    ]

    if replies:
        lines.append("--- Thread replies ---")
        for r in replies:
            r_uid    = r.get("user", "unknown")
            r_sender = user_cache.get(r_uid, r_uid)
            r_time   = format_ts(r.get("ts", ""))
            r_body   = r.get("text", "")
            lines.append(f"  [{r_time}] {r_sender}: {r_body}")

    lines.append("[MSG_END]")
    return "\n".join(lines)


def process_attachments(files: list, logger) -> list[str]:
    """
    Downloads each file in the Slack `files` list.
    Returns a list of saved filenames (for wikilinks).
    """
    saved = []
    for f in files:
        name  = f.get("name", f"slack_file_{f.get('id', 'unknown')}")
        url   = f.get("url_private_download") or f.get("url_private")
        fsize = f.get("size", 0)

        if not url:
            logger.warning(f"No download URL for file: {name}")
            continue

        result = download_file(
            url=url,
            dest_folder=ATTACH_DIR,
            filename=name,
            headers={"Authorization": f"Bearer {SLACK_TOKEN}"},
        )
        if result:
            saved.append(result)

    return saved


# ---------------------------------------------------------------------------
# Main sync logic
# ---------------------------------------------------------------------------

def run():
    logger = setup_logging()
    logger.info("=" * 60)
    logger.info("Slack ingestion started")

    if not SLACK_TOKEN:
        logger.error("SLACK_USER_TOKEN not set in .env. Exiting.")
        sys.exit(1)

    state = load_sync_state()
    slack_state = state.get("slack", {})

    # Default: look back 24 hours on first run
    last_ts_float = slack_state.get(
        "last_sync_ts",
        (datetime.now(timezone.utc) - timedelta(hours=24)).timestamp(),
    )
    last_ts_str = str(last_ts_float)

    # ── BULK USER CACHE (one API call) ──────────────────────────────────────
    user_cache = build_user_cache(logger)

    # ── CHANNEL LIST ────────────────────────────────────────────────────────
    channels = get_channel_list(logger)
    if not channels:
        logger.info("No channels found to sync. Exiting.")
        sys.exit(0)

    total_messages = 0
    all_entries = []

    for channel in channels:
        ch_id   = channel["id"]
        ch_name = channel["name"]
        logger.info(f"Fetching #{ch_name} since {format_ts(last_ts_str)}...")

        # ── FETCH MESSAGES ─────────────────────────────────────────────────
        data = slack_get(logger, "conversations.history", {
            "channel": ch_id,
            "oldest":  last_ts_str,
            "limit":   200,
        })
        if not data:
            logger.warning(f"Could not fetch #{ch_name}. Skipping.")
            continue

        messages = data.get("messages", [])
        if not messages:
            logger.info(f"  No new messages in #{ch_name}.")
            continue

        # Slack returns newest messages first. We reverse them to oldest first
        # so that when we prepend to the log, the newest message is prepended LAST
        # and ends up at the very top of the file.
        messages.reverse()

        logger.info(f"  {len(messages)} message(s) found in #{ch_name}.")
        total_messages += len(messages)

        # Separate threaded parents from standalone messages
        # Threaded replies appear as separate messages in history with subtype="bot_message"
        # or with thread_ts set. We skip replies here and fetch the full thread separately.
        standalone_batch = []  # List of [MSG_START]...[MSG_END] strings

        for msg in messages:
            msg_ts      = msg.get("ts", "")
            thread_ts   = msg.get("thread_ts", "")
            reply_count = msg.get("reply_count", 0)

            # Skip reply messages — they'll be fetched as part of the thread
            if thread_ts and thread_ts != msg_ts:
                continue

            # Fetch thread replies if this is a parent message with replies
            replies = []
            if reply_count > 0:
                thread_data = slack_get(logger, "conversations.replies", {
                    "channel": ch_id,
                    "ts":      thread_ts or msg_ts,
                })
                if thread_data:
                    # First message in replies IS the parent; skip it
                    replies = thread_data.get("messages", [])[1:]

            # Download any files attached to this message
            file_links = []
            if msg.get("files"):
                saved = process_attachments(msg["files"], logger)
                file_links = format_attachment_links(saved)

            # Build the delimited block
            block = build_msg_block(msg, ch_name, user_cache, replies)
            if file_links:
                block += f"\n{file_links}"

            if replies:
                # Threaded conversations get their own LLM call immediately
                summary = summarise_with_llm(block, "slack")
                all_entries.append(summary)
            else:
                # Standalone messages are batched (up to 10 per LLM call)
                standalone_batch.append(block)
                if len(standalone_batch) >= 10:
                    combined = "\n\n".join(standalone_batch)
                    summary  = summarise_with_llm(combined, "slack")
                    all_entries.append(summary)
                    standalone_batch = []

        # Flush any remaining standalone messages in this channel
        if standalone_batch:
            combined = "\n\n".join(standalone_batch)
            summary  = summarise_with_llm(combined, "slack")
            all_entries.append(summary)

    # ── NO-UPDATE CHECK ─────────────────────────────────────────────────────
    if total_messages == 0:
        logger.info("No new Slack messages since last sync. Exiting cleanly.")
        sys.exit(0)

    # ── WRITE TO OBSIDIAN ───────────────────────────────────────────────────
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    for entry in all_entries:
        full_entry = f"*Synced at {now_str}*\n\n{entry}"
        prepend_to_log("Slack_Log.md", full_entry)

    # ── UPDATE STATE ─────────────────────────────────────────────────────────
    state["slack"] = {
        "last_sync_ts": datetime.now(timezone.utc).timestamp(),
        "last_sync_human": now_str,
    }
    save_sync_state(state)

    logger.info(
        f"Slack sync complete. {total_messages} message(s) processed, "
        f"{len(all_entries)} log entries written."
    )


if __name__ == "__main__":
    run()
