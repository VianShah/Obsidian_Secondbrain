"""
ingest_gmail.py
---------------
Standalone Gmail ingestion script for the Obsidian App Connectors system.

Uses IMAP over SSL with an App Password — NO Google Cloud OAuth required.

Usage:
    python ingest_gmail.py

Auth:   GMAIL_USER + GMAIL_APP_PASSWORD in .env
Output: Inputs/Email_Log.md in the Obsidian vault
Files:  Inputs/Attachments/Email/ in the Obsidian vault
"""

import os
import sys
import imaplib
import email as email_lib
from email.header import decode_header, make_header
from datetime import datetime, timezone, timedelta
from pathlib import Path
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Load shared module from same directory
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(__file__))
from process_ingest import (
    setup_logging,
    summarise_with_llm,
    prepend_to_log,
    format_attachment_links,
    load_sync_state,
    save_sync_state,
    VAULT_ROOT,
    MAX_ATTACHMENT_MB,
    BLOCKED_EXTENSIONS,
)

# ---------------------------------------------------------------------------
# Load env
# ---------------------------------------------------------------------------
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

GMAIL_USER     = os.getenv("GMAIL_USER", "")
GMAIL_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")
IMAP_HOST      = "imap.gmail.com"
IMAP_PORT      = 993

ATTACH_DIR = os.path.join(VAULT_ROOT, "Inputs", "Attachments", "Email")

# ---------------------------------------------------------------------------
# Header decoding helper
# ---------------------------------------------------------------------------

def decode_header_value(raw_value: str) -> str:
    """Decodes RFC 2047-encoded email headers (handles UTF-8, Base64, QP)."""
    if not raw_value:
        return ""
    try:
        return str(make_header(decode_header(raw_value)))
    except Exception:
        return raw_value


# ---------------------------------------------------------------------------
# Body extraction
# ---------------------------------------------------------------------------

def extract_body(msg: email_lib.message.Message) -> str:
    """
    Walks MIME parts to extract the best available plain-text body.
    Preference order: text/plain > text/html (stripped via BeautifulSoup4).
    Returns a clean text string.
    """
    plain_body = None
    html_body  = None

    for part in msg.walk():
        content_type        = part.get_content_type()
        content_disposition = str(part.get("Content-Disposition", ""))

        # Skip attachments — handled separately
        if "attachment" in content_disposition:
            continue

        if content_type == "text/plain" and plain_body is None:
            payload = part.get_payload(decode=True)
            if payload:
                charset    = part.get_content_charset() or "utf-8"
                plain_body = payload.decode(charset, errors="replace")

        elif content_type == "text/html" and html_body is None:
            payload = part.get_payload(decode=True)
            if payload:
                charset = part.get_content_charset() or "utf-8"
                html_raw = payload.decode(charset, errors="replace")
                try:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(html_raw, "html.parser")
                    # Remove junk tags that bloat token count
                    for tag in soup(["script", "style", "img", "head", "meta", "link"]):
                        tag.decompose()
                    html_body = soup.get_text(separator="\n", strip=True)
                except ImportError:
                    # Fallback: strip all HTML tags with a basic regex approach
                    import re
                    html_body = re.sub(r"<[^>]+>", " ", html_raw)
                    html_body = re.sub(r"\s+", " ", html_body).strip()

    body = plain_body or html_body or "(No readable body content)"

    # Trim excessively long bodies to keep Gemini tokens reasonable
    max_chars = 4000
    if len(body) > max_chars:
        body = body[:max_chars] + "\n\n[... content truncated for processing ...]"

    return body


# ---------------------------------------------------------------------------
# Attachment extraction
# ---------------------------------------------------------------------------

def extract_attachments(msg: email_lib.message.Message, logger) -> list[str]:
    """
    Walks MIME parts to find and save email attachments.
    Returns a list of saved filenames (for wikilinks).
    """
    saved = []
    size_limit = MAX_ATTACHMENT_MB * 1024 * 1024

    for part in msg.walk():
        content_disposition = str(part.get("Content-Disposition", ""))
        if "attachment" not in content_disposition:
            continue

        filename = part.get_filename()
        if not filename:
            continue

        # Decode RFC 2047 encoded filenames
        filename = decode_header_value(filename)

        ext = Path(filename).suffix.lower()
        if ext in BLOCKED_EXTENSIONS:
            logger.info(f"Skipped blocked attachment type ({ext}): {filename}")
            continue

        payload = part.get_payload(decode=True)
        if not payload:
            continue

        if len(payload) > size_limit:
            logger.info(
                f"Skipped oversized attachment "
                f"({len(payload) // 1024 // 1024} MB > {MAX_ATTACHMENT_MB} MB): {filename}"
            )
            continue

        # Sanitise filename
        safe_filename = "".join(
            c if c.isalnum() or c in "._-" else "_" for c in filename
        )
        date_prefix = datetime.now().strftime("%Y-%m-%d")
        saved_name  = f"{date_prefix}_{safe_filename}"
        dest_path   = os.path.join(ATTACH_DIR, saved_name)

        if os.path.exists(dest_path):
            logger.info(f"Already saved, skipping: {saved_name}")
            saved.append(saved_name)
            continue

        os.makedirs(ATTACH_DIR, exist_ok=True)
        try:
            with open(dest_path, "wb") as f:
                f.write(payload)
            logger.info(f"Saved attachment: {saved_name} ({len(payload) // 1024} KB)")
            saved.append(saved_name)
        except OSError as e:
            logger.error(f"Could not save attachment {filename}: {e}")

    return saved


# ---------------------------------------------------------------------------
# Main sync logic
# ---------------------------------------------------------------------------

def run():
    logger = setup_logging()
    logger.info("=" * 60)
    logger.info("Gmail ingestion started")

    if not GMAIL_USER or not GMAIL_PASSWORD:
        logger.error("GMAIL_USER or GMAIL_APP_PASSWORD not set in .env. Exiting.")
        sys.exit(1)

    state       = load_sync_state()
    gmail_state = state.get("gmail", {})

    # Default: look back 1 day on first run
    yesterday    = (datetime.now() - timedelta(days=1)).strftime("%d-%b-%Y")
    last_date    = gmail_state.get("last_sync_date", yesterday)
    last_uid     = int(gmail_state.get("last_uid", 0))

    # ── CONNECT & LOGIN ──────────────────────────────────────────────────────
    try:
        mail = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
        mail.login(GMAIL_USER, GMAIL_PASSWORD)
        logger.info(f"Logged in to Gmail as {GMAIL_USER}")
    except imaplib.IMAP4.error as e:
        logger.error(
            f"Gmail login failed: {e}\n"
            f"Check GMAIL_USER and GMAIL_APP_PASSWORD in .env.\n"
            f"Make sure 2-Step Verification is enabled and you're using an App Password."
        )
        sys.exit(1)
    except Exception as e:
        logger.error(f"Could not connect to Gmail IMAP server: {e}")
        sys.exit(1)

    try:
        mail.select("INBOX")

        # ── SEARCH FOR NEW EMAILS ────────────────────────────────────────────
        status, uid_list = mail.uid("search", None, f"SINCE {last_date}")
        if status != "OK":
            logger.error(f"IMAP search failed: {status}")
            sys.exit(1)

        uids = uid_list[0].split()

        # ── NO-UPDATE CHECK (FILTER BY UID) ──────────────────────────────────
        new_uids = []
        for u in uids:
            try:
                num = int(u)
                if num > last_uid:
                    new_uids.append(u)
            except ValueError:
                pass

        if not new_uids:
            logger.info(f"No new emails since UID {last_uid}. Exiting cleanly.")
            sys.exit(0)

        # Track the maximum UID in this batch
        max_seen_uid = max([int(u) for u in new_uids])

        logger.info(f"Found {len(new_uids)} new email(s) since UID {last_uid}.")

        # ── PROCESS EACH EMAIL ───────────────────────────────────────────────
        email_blocks   = []
        total_attachments = 0

        for uid in new_uids:
            try:
                status, raw_data = mail.uid("fetch", uid, "(RFC822)")
                if status != "OK" or not raw_data or not raw_data[0]:
                    logger.warning(f"Could not fetch email UID {uid}. Skipping.")
                    continue

                raw_email = raw_data[0][1]
                msg = email_lib.message_from_bytes(raw_email)

                # -- Parse headers
                from_raw    = msg.get("From", "Unknown")
                to_raw      = msg.get("To", "")
                subject_raw = msg.get("Subject", "(No Subject)")
                date_raw    = msg.get("Date", "")

                from_addr   = decode_header_value(from_raw)
                subject     = decode_header_value(subject_raw)

                # -- Extract body
                body = extract_body(msg)

                # -- Extract and save attachments
                saved_attachments = extract_attachments(msg, logger)
                total_attachments += len(saved_attachments)
                attach_block = format_attachment_links(saved_attachments)

                # -- Build [MSG_START]...[MSG_END] block
                block_lines = [
                    f"[MSG_START] Sender: {from_addr} | Subject: {subject} | Date: {date_raw}",
                    body,
                ]
                if attach_block:
                    block_lines.append(attach_block)
                block_lines.append("[MSG_END]")

                email_blocks.append("\n".join(block_lines))

            except Exception as e:
                logger.error(f"Error processing email UID {uid}: {e}")
                continue

        if not email_blocks:
            logger.info("All fetched emails failed to parse. Exiting.")
            sys.exit(0)

        # ── LLM PROCESSING (batch: 5 emails per call) ────────────────────────
        # Emails are longer than Slack messages, so we use smaller batches
        BATCH_SIZE = 5
        all_entries = []

        for i in range(0, len(email_blocks), BATCH_SIZE):
            batch    = email_blocks[i:i + BATCH_SIZE]
            combined = "\n\n".join(batch)
            summary  = summarise_with_llm(combined, "email")
            all_entries.append(summary)

        # ── WRITE TO OBSIDIAN ─────────────────────────────────────────────────
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        for entry in all_entries:
            full_entry = f"*Synced at {now_str}*\n\n{entry}"
            prepend_to_log("Email_Log.md", full_entry)

        # ── UPDATE STATE ──────────────────────────────────────────────────────
        state["gmail"] = {
            "last_sync_date":  datetime.now().strftime("%d-%b-%Y"),
            "last_sync_human": now_str,
            "last_uid":        max_seen_uid,
        }
        save_sync_state(state)

        logger.info(
            f"Gmail sync complete. {len(new_uids)} email(s) processed, "
            f"{total_attachments} attachment(s) saved, "
            f"{len(all_entries)} log entries written."
        )

    finally:
        try:
            mail.logout()
        except Exception:
            pass


if __name__ == "__main__":
    run()
