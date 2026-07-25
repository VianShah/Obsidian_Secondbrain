"""
process_ingest.py
-----------------
Shared core module for App Connectors.
Imported by ingest_slack.py and ingest_gmail.py.

Functions:
  setup_logging()             -> logging.Logger
  summarise_with_llm()        -> str
  safe_append()               -> None
  append_to_log()             -> None
  download_file()             -> str | None
  format_attachment_links()   -> str
  load_sync_state()           -> dict
  save_sync_state()           -> None
"""

import os
import json
import time
import logging
import tempfile
import requests
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Load .env from the same directory as this script
# ---------------------------------------------------------------------------
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

VAULT_ROOT     = os.getenv("VAULT_ROOT", r"C:\Users\Vian C S SHAH\Desktop\Obsidian")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
LOG_FOLDER     = os.getenv("LOG_FOLDER", "Inputs")
STATE_FILE     = os.path.join(os.path.dirname(__file__), "sync_state.json")

MAX_ATTACHMENT_MB = int(os.getenv("MAX_ATTACHMENT_SIZE_MB", "25"))

BLOCKED_EXTENSIONS = {
    ".exe", ".msi", ".bat", ".cmd", ".ps1", ".dll",
    ".scr", ".vbs", ".jar", ".sh", ".bin", ".gif",
}

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
_logger = None


def setup_logging(name: str = "app_connectors") -> logging.Logger:
    """
    Returns a logger that writes to console AND a rotating file
    at {script_dir}/logs/sync.log (5 MB max, 3 backups).
    """
    global _logger
    if _logger is not None:
        return _logger

    log_dir = os.path.join(os.path.dirname(__file__), "logs")
    os.makedirs(log_dir, exist_ok=True)

    fmt = logging.Formatter(
        "[%(asctime)s IST] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = RotatingFileHandler(
        os.path.join(log_dir, "sync.log"),
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(fmt)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(fmt)

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    _logger = logger
    return logger


def _get_logger() -> logging.Logger:
    return _logger or setup_logging()


# ---------------------------------------------------------------------------
# LLM Processor
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are a knowledge assistant for the Predixion AI Second Brain.

## Input Format
Messages are wrapped in [MSG_START]...[MSG_END] delimiters.
Each block contains: Sender, Channel/Source, Time, and the message body.

## Rules
- Process each [MSG_START] block INDEPENDENTLY. Never merge attribution across blocks.
- Never attribute User A's statement to User B.
- If a thread is provided, summarise the entire thread as ONE conversation.
- If attachments are mentioned or tagged, include them in the summary.

## Output Format (repeat for each logical conversation)
### {Channel/Source} | {Time}
**Summary:** 2-3 sentence plain-English summary.
**Key Entities:** [[Person]], [[Project]], [[Company]] (use Obsidian [[wikilinks]])
**Action Items:**
- [ ] Task description - Owner: [[Name]] (or TBD)
**Priority:** Low / Medium / High / Urgent

## Constraints
- Never fabricate details. Mark unknowns as TBD.
- Use [[wikilinks]] for ALL people, companies, and projects.
- Use Indian English spelling conventions.
- Keep total output under 400 words.
"""


def summarise_with_llm(raw_text: str, source_type: str) -> str:
    """
    Sends raw_text to Gemini API and returns structured markdown.
    On any failure, returns raw_text silently so no data is ever lost.
    """
    logger = _get_logger()

    if not GEMINI_API_KEY:
        logger.warning("GEMINI_API_KEY not set. Writing raw content.")
        return _fallback_block(raw_text, "GEMINI_API_KEY not set in .env")

    try:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)

        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=SYSTEM_PROMPT,
        )

        prompt = (
            f"Source type: {source_type.upper()}\n\n"
            f"Process the following messages and produce structured markdown output:\n\n"
            f"{raw_text}"
        )

        for attempt in range(5):
            try:
                response = model.generate_content(prompt)
                return response.text.strip()
            except Exception as e:
                err_str = str(e).lower()
                if "429" in err_str or "quota" in err_str:
                    wait_time = 45 * (attempt + 1)
                    logger.warning(f"Gemini API rate limit hit. Waiting {wait_time}s before retry {attempt+1}/5...")
                    time.sleep(wait_time)
                else:
                    raise e
        
        raise Exception("Exceeded max retries for Gemini API due to rate limits.")

    except Exception as e:
        logger.error(f"LLM processing failed: {e}")
        return _fallback_block(raw_text, str(e))


def _fallback_block(raw_text: str, reason: str) -> str:
    return raw_text


# ---------------------------------------------------------------------------
# Obsidian Writer
# ---------------------------------------------------------------------------

LOG_FILE_FRONTMATTER = {
    "Slack_Log.md": (
        "---\n"
        "type: app-connector-log\n"
        "source: slack\n"
        "auto-generated: true\n"
        "---\n"
        "# Slack Log\n\n"
        "> Auto-populated by the Obsidian App Connectors sync engine.\n"
        "> Do not edit manually - new entries are inserted at the top automatically.\n\n"
    ),
    "Email_Log.md": (
        "---\n"
        "type: app-connector-log\n"
        "source: gmail\n"
        "auto-generated: true\n"
        "---\n"
        "# Email Log\n\n"
        "> Auto-populated by the Obsidian App Connectors sync engine.\n"
        "> Do not edit manually - new entries are inserted at the top automatically.\n\n"
    ),
}


def safe_append(filepath: str, text: str, max_retries: int = 3) -> None:
    """
    Appends text to filepath with exponential backoff retry.
    No OS file locks - safe to use alongside Obsidian Sync / OneDrive / Git.
    """
    logger = _get_logger()
    for attempt in range(max_retries):
        try:
            with open(filepath, "a", encoding="utf-8") as f:
                f.write(text)
            return
        except PermissionError:
            wait = 2 ** attempt  # 1s, 2s, 4s
            logger.warning(
                f"File locked by another process (attempt {attempt+1}/{max_retries}), "
                f"retrying in {wait}s: {filepath}"
            )
            time.sleep(wait)
    logger.error(f"Failed to write to {filepath} after {max_retries} retries. Entry lost.")


def prepend_to_log(log_filename: str, entry_markdown: str) -> None:
    """
    Prepends an entry to Inputs/{log_filename} inside the vault, just below the header.
    Creates the file with a header frontmatter block if it doesn't exist.
    """
    log_dir = os.path.join(VAULT_ROOT, LOG_FOLDER)
    os.makedirs(log_dir, exist_ok=True)

    filepath = os.path.join(log_dir, log_filename)

    header = LOG_FILE_FRONTMATTER.get(
        log_filename,
        (
            "---\n"
            "type: app-connector-log\n"
            "auto-generated: true\n"
            "---\n"
            f"# {log_filename.replace('_', ' ').replace('.md', '')}\n\n"
        ),
    )

    # Read existing content if file exists
    existing_content = ""
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            existing_content = f.read()
    else:
        existing_content = header

    # Insert the new entry right after the header
    if existing_content.startswith(header):
        tail = existing_content[len(header):]
        new_content = header + f"---\n\n{entry_markdown}\n\n" + tail
    else:
        new_content = header + f"---\n\n{entry_markdown}\n\n" + existing_content

    # Safe write (overwrite entirely)
    logger = _get_logger()
    for attempt in range(3):
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(new_content)
            logger.info(f"Prepended entry to {log_filename}")
            return
        except PermissionError:
            wait = 2 ** attempt
            time.sleep(wait)
    logger.error(f"Failed to write to {filepath} after 3 retries. Entry lost.")


# ---------------------------------------------------------------------------
# File Downloader
# ---------------------------------------------------------------------------


def download_file(
    url: str,
    dest_folder: str,
    filename: str,
    headers: dict = None,
    max_size_mb: int = None,
) -> str | None:
    """
    Downloads a file from url to dest_folder/{date}_{filename}.

    Returns:
        The saved filename (e.g. "2026-07-13_report.pdf") if successful.
        None if skipped (blocked type, oversized, duplicate, or error).
    """
    logger = _get_logger()
    if max_size_mb is None:
        max_size_mb = MAX_ATTACHMENT_MB

    # Safety: blocked extension check
    ext = Path(filename).suffix.lower()
    if ext in BLOCKED_EXTENSIONS:
        logger.info(f"Skipped blocked file type ({ext}): {filename}")
        return None

    # Build destination path with date prefix to avoid collisions
    date_prefix = datetime.now().strftime("%Y-%m-%d")
    # Sanitise filename: replace spaces and unsafe chars with underscores
    safe_filename = "".join(
        c if c.isalnum() or c in "._-" else "_" for c in filename
    )
    saved_name = f"{date_prefix}_{safe_filename}"
    dest_path = os.path.join(dest_folder, saved_name)

    # Duplicate check
    if os.path.exists(dest_path):
        logger.info(f"Already downloaded, skipping: {saved_name}")
        return saved_name

    os.makedirs(dest_folder, exist_ok=True)

    try:
        response = requests.get(
            url,
            headers=headers or {},
            stream=True,
            timeout=30,
        )
        response.raise_for_status()

        # Check Content-Length header before streaming
        content_length = int(response.headers.get("content-length", 0))
        size_limit = max_size_mb * 1024 * 1024
        if content_length > size_limit:
            logger.info(
                f"Skipped oversized file ({content_length // 1024 // 1024} MB > "
                f"{max_size_mb} MB limit): {filename}"
            )
            return None

        # Stream to temp file first, then rename atomically
        tmp_fd, tmp_path = tempfile.mkstemp(dir=dest_folder)
        downloaded = 0
        try:
            with os.fdopen(tmp_fd, "wb") as tmp_file:
                for chunk in response.iter_content(chunk_size=8192):
                    downloaded += len(chunk)
                    if downloaded > size_limit:
                        logger.info(
                            f"Aborted download (exceeded {max_size_mb} MB mid-stream): {filename}"
                        )
                        os.remove(tmp_path)
                        return None
                    tmp_file.write(chunk)
            os.replace(tmp_path, dest_path)
        except Exception:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise

        logger.info(f"Downloaded: {saved_name} ({downloaded // 1024} KB)")
        return saved_name

    except requests.RequestException as e:
        logger.error(f"Failed to download {filename}: {e}")
        return None


def format_attachment_links(saved_names: list) -> str:
    """
    Formats a list of saved filenames as Obsidian wikilink embed lines.
    Images use ![[...]] (inline render). Other files use [[...]] (link).
    Returns an empty string if the list is empty.
    """
    if not saved_names:
        return ""

    image_exts = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
    lines = []
    for name in saved_names:
        ext = Path(name).suffix.lower()
        prefix = "!" if ext in image_exts else ""
        lines.append(f"- {prefix}[[{name}]]")

    return "**Attachments:**\n" + "\n".join(lines)


# ---------------------------------------------------------------------------
# Sync State
# ---------------------------------------------------------------------------


def load_sync_state() -> dict:
    """Reads sync_state.json. Returns {} if the file doesn't exist or is corrupt."""
    if not os.path.exists(STATE_FILE):
        return {}
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        _get_logger().warning(f"Could not read sync_state.json: {e}. Starting fresh.")
        return {}


def save_sync_state(state: dict) -> None:
    """Writes sync_state.json atomically using a temp file + os.replace."""
    tmp_fd, tmp_path = tempfile.mkstemp(dir=os.path.dirname(STATE_FILE))
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
        os.replace(tmp_path, STATE_FILE)
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        _get_logger().error(f"Failed to save sync_state.json: {e}")
