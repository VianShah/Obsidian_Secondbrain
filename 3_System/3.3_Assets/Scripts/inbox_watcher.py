import time
import os
import re
import json
import shutil
import subprocess
import frontmatter
import google.generativeai as genai
from dotenv import load_dotenv
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Resolve vault root relative to this script's location
# Scripts/ -> 3.3_Assets/ -> 3_System/ -> vault root
VAULT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

# Load env for Gemini API Key
ENV_PATH = os.path.join(os.path.dirname(__file__), "sync", ".env")
load_dotenv(ENV_PATH)
if os.getenv("GEMINI_API_KEY"):
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
WIKI_DIR = os.path.join(VAULT_ROOT, "Company Wiki")
TRANSCRIBE_SCRIPT = os.path.join(VAULT_ROOT, "transcribe_only.py")

SUPPORTED_EXTENSIONS = ('.txt', '.md', '.pdf', '.m4a', '.mp4', '.docx', '.mp3', '.wav', '.ogg', '.html', '.htm', '.url')
AUDIO_EXTENSIONS = ('.m4a', '.mp4', '.mp3', '.wav', '.ogg')
TEXT_EXTENSIONS = ('.txt', '.md')
PDF_EXTENSIONS = ('.pdf',)
DOCX_EXTENSIONS = ('.docx',)
HTML_EXTENSIONS = ('.html', '.htm', '.url')

os.makedirs(WIKI_DIR, exist_ok=True)


def infer_type(content, filename):
    """Guess the content type for the staging note. Check filename first, then content."""
    fname_lower = filename.lower()
    content_lower = content.lower()
    # Filename-based checks (highest confidence)
    if any(kw in fname_lower for kw in ['competitor', 'analysis', 'positioning', 'vs ', 'comparison']):
        return 'competitor'
    if any(kw in fname_lower for kw in ['standup', 'daily', 'scrum']):
        return 'standup'
    if any(kw in fname_lower for kw in ['meeting', 'call', 'sync']):
        return 'meeting'
    if any(kw in fname_lower for kw in ['decision', 'approved', 'rejected']):
        return 'decision'
    if any(kw in fname_lower for kw in ['customer', 'client', 'account']):
        return 'customer'
    # Content-based fallback
    if any(kw in content_lower for kw in ['yesterday', 'today', 'blocker', 'standup', 'working on']):
        return 'standup'
    if any(kw in content_lower for kw in ['attendees', 'agenda', 'discussed', 'action items']):
        return 'meeting'
    if any(kw in content_lower for kw in ['competitor', 'vs ', 'comparison', 'positioning', 'market share']):
        return 'competitor'
    if any(kw in content_lower for kw in ['decided', 'decision', 'approved', 'rejected']):
        return 'decision'
    if any(kw in content_lower for kw in ['customer', 'client', 'account', 'opportunity']):
        return 'customer'
    return 'unknown'


def suggest_tags(inferred_type):
    """Return tag suggestions based on inferred type."""
    tag_map = {
        'standup': ['#team', '#standups'],
        'meeting': ['#business-ops', '#clients'],
        'competitor': ['#competitors', '#business-ops'],
        'customer': ['#clients', '#business-ops'],
        'decision': ['#decisions', '#business-ops'],
        'unknown': ['#inbox', '#review-needed'],
    }
    return tag_map.get(inferred_type, ['#inbox'])


def suggest_folder(inferred_type):
    """Return folder suggestion based on inferred type."""
    now = datetime.now()
    date_str = now.strftime('%Y-%m-%d')
    folder_map = {
        'standup': f'1_Team_Ops/1.1_Daily_Standups/{date_str}/',
        'meeting': '2_Business_Ops/2.5_Meetings/',
        'competitor': '2_Business_Ops/2.2_Competitor_Matrix/',
        'customer': '2_Business_Ops/2.1_Customer_Intel/',
        'decision': '2_Business_Ops/2.3_Decision_Logs/',
        'unknown': 'Company Wiki/',
    }
    return folder_map.get(inferred_type, 'Company Wiki/')


def read_text_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()


def read_pdf_file(filepath):
    """Try to extract text from a PDF using pdfminer or pypdf2."""
    try:
        from pdfminer.high_level import extract_text
        return extract_text(filepath)
    except ImportError:
        pass
    try:
        import PyPDF2
        text = []
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text.append(page.extract_text() or '')
        return '\n'.join(text)
    except ImportError:
        return f"[PDF content could not be extracted — install pdfminer.six or PyPDF2]\nFilename: {os.path.basename(filepath)}"


def read_docx_file(filepath):
    try:
        import docx
        doc = docx.Document(filepath)
        return '\n'.join([para.text for para in doc.paragraphs])
    except ImportError:
        return f"[DOCX content could not be extracted — install python-docx]\nFilename: {os.path.basename(filepath)}"


def read_html_file(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    try:
        if ext == '.url':
            # Parse Windows .url file
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                for line in content.splitlines():
                    if line.startswith("URL="):
                        url = line.split("=", 1)[1]
                        import requests
                        from bs4 import BeautifulSoup
                        try:
                            resp = requests.get(url, timeout=10)
                            soup = BeautifulSoup(resp.text, 'html.parser')
                            return f"Source URL: {url}\n\n" + soup.get_text(separator='\\n', strip=True)
                        except Exception as e:
                            return f"Source URL: {url}\n[Could not fetch web page: {e}]"
            return "[Invalid .url file]"
        else:
            # Parse local HTML file
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(f.read(), 'html.parser')
                return soup.get_text(separator='\\n', strip=True)
    except ImportError:
        return f"[HTML content could not be extracted — install beautifulsoup4 and requests]\nFilename: {os.path.basename(filepath)}"


def transcribe_audio(filepath):
    """Run transcribe_only.py as a subprocess and return text."""
    temp_log = filepath + ".transcribe.log"
    try:
        with open(temp_log, "w", encoding="utf-8") as log_file:
            subprocess.run(
                ['python', TRANSCRIBE_SCRIPT, filepath],
                stdout=log_file, stderr=subprocess.STDOUT, timeout=900
            )
        with open(temp_log, "r", encoding="utf-8") as f:
            stdout_content = f.read().strip()
        # Find the JSON output, ignoring any preamble or whisper warnings
        try:
            # We expect the last line (or something formatted as JSON) to be the output
            json_start = stdout_content.find('{"success":')
            if json_start != -1:
                data = json.loads(stdout_content[json_start:])
                if data.get('success'):
                    return data['text']
                return f"[Transcription failed: {data.get('error', 'unknown')}]"
            else:
                return f"[Transcription parse failed. Output was: {stdout_content[:200]}...]"
        except json.JSONDecodeError:
            return f"[Transcription failed to decode JSON. Output was: {stdout_content[:200]}...]"
    except Exception as e:
        return f"[Transcription error: {e}]"
    finally:
        if os.path.exists(temp_log):
            try:
                os.remove(temp_log)
            except:
                pass


def write_staging_note(filename, content, inferred_type):
    """Write a formatted staging note into Company Wiki/ with metadata."""
    now = datetime.now()
    date_str = now.strftime('%Y-%m-%d')
    timestamp = now.strftime('%Y-%m-%d %H:%M')
    tags = suggest_tags(inferred_type)
    folder = suggest_folder(inferred_type)
    # Strip '#' for valid YAML array syntax in Obsidian frontmatter
    yaml_tags = [t.replace('#', '') for t in tags]
    tag_str = ', '.join(yaml_tags)

    slug = re.sub(r'[^\w\s-]', '', os.path.splitext(filename)[0]).strip()
    slug = re.sub(r'\s+', '-', slug)[:60]
    staging_filename = f"{date_str} - INBOX - {slug}.md"
    staging_path = os.path.join(WIKI_DIR, staging_filename)

    frontmatter_text = f"""---
type: inbox-staging
source-file: {filename}
ingested-at: {timestamp}
inferred-type: {inferred_type}
suggested-tags: [{tag_str}]
suggested-folder: {folder}
approve_and_process: false
status: pending-review
---"""

    body = f"""# 📥 Inbox: {os.path.splitext(filename)[0]}

> **Auto-ingested from Inbox on {timestamp}.**
> Inferred type: `{inferred_type}` | Suggested folder: `{folder}`
> Suggested tags: {tag_str}
>
> **Review this note and tell the agent to move it to its final destination.**

---

## Raw Content

{content}
"""

    with open(staging_path, 'w', encoding='utf-8') as f:
        f.write(frontmatter_text + '\n' + body)

    print(f"\n[INBOX_PROCESSED] Staging note written: {staging_filename}")
    print(f"  -> Inferred type : {inferred_type}")
    print(f"  -> Suggested tags: {tag_str}")
    print(f"  -> Move to       : {folder}")
    print(f"  -> Review at     : Company Wiki/{staging_filename}\n")
    return staging_path


def process_file(filepath):
    filename = os.path.basename(filepath)
    ext = os.path.splitext(filepath)[1].lower()
    print(f"\n[INBOX_DETECTED] New file: {filename}")

    try:
        # Extract content based on file type
        if ext in TEXT_EXTENSIONS:
            content = read_text_file(filepath)
        elif ext in PDF_EXTENSIONS:
            content = read_pdf_file(filepath)
        elif ext in DOCX_EXTENSIONS:
            content = read_docx_file(filepath)
        elif ext in HTML_EXTENSIONS:
            content = read_html_file(filepath)
        elif ext in AUDIO_EXTENSIONS:
            print(f"  -> Transcribing audio (this may take a moment)...")
            content = transcribe_audio(filepath)
        else:
            content = f"[Binary file — could not extract text content]\nFilename: {filename}"

        inferred_type = infer_type(content, filename)
        write_staging_note(filename, content, inferred_type)

        # Move original to a processed subfolder inside Inbox (keeps Inbox clean)
        try:
            processed_dir = os.path.join(VAULT_ROOT, "Inbox", "_processed")
            os.makedirs(processed_dir, exist_ok=True)
            shutil.move(filepath, os.path.join(processed_dir, filename))
            print(f"  -> Original moved to Inbox/_processed/{filename}")
        except Exception as move_err:
            print(f"  [WARN] Could not move original file: {move_err}")
            try:
                os.remove(filepath)
                print(f"  -> Original deleted from Inbox (move failed, used delete fallback)")
            except Exception as del_err:
                print(f"  [WARN] Could not delete original either: {del_err}")

    except Exception as e:
        print(f"[INBOX_ERROR] Failed to process {filename}: {e}")


def process_existing_files(inbox_path):
    """Process any files already sitting in Inbox."""
    processed_any = False
    for fname in os.listdir(inbox_path):
        fpath = os.path.join(inbox_path, fname)
        if os.path.isfile(fpath) and fname.lower().endswith(SUPPORTED_EXTENSIONS):
            processed_any = True
            process_file(fpath)
    if not processed_any:
        print("[INBOX_CLEAN] No new files found in Inbox.")


def process_approved_notes():
    """Scan Company Wiki for checked notes, format them with LLM, and move them."""
    print("\n[INBOX_PROCESSOR] Checking for approved staging notes...")
    
    if not os.getenv("GEMINI_API_KEY"):
        print("  [ERROR] GEMINI_API_KEY not found in .env. Skipping LLM processing.")
        return

    TEMPLATE_MAP = {
        'standup': 'Standup Note.md',
        'meeting': 'Meeting Note.md',
        'competitor': 'Competitor Profile.md',
        'customer': 'Customer Profile - Enterprise.md',
        'decision': 'Decision Log Entry.md'
    }

    processed_any = False
    for fname in os.listdir(WIKI_DIR):
        if not fname.endswith(".md") or " - INBOX - " not in fname:
            continue
        
        fpath = os.path.join(WIKI_DIR, fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                note = frontmatter.load(f)
            
            if note.get("approve_and_process") is True:
                processed_any = True
                print(f"  -> Processing approved note: {fname}")
                inferred_type = note.get("inferred-type", "unknown")
                suggested_folder = note.get("suggested-folder", "Company Wiki/")
                
                template_name = TEMPLATE_MAP.get(inferred_type)
                template_content = ""
                if template_name:
                    tpath = os.path.join(VAULT_ROOT, "3_System", "3.1_Templates", template_name)
                    if os.path.exists(tpath):
                        with open(tpath, "r", encoding="utf-8") as tf:
                            template_content = tf.read()
                
                raw_content = note.content
                
                prompt = "You are a helpful assistant. Take the following raw notes and format them cleanly.\n\n"
                if template_content:
                    prompt += f"Please use this exact markdown template structure, filling in the details from the raw notes. Do not output anything outside the template. Leave unknowns as TBD or blank.\n\nTEMPLATE:\n{template_content}\n\n"
                prompt += f"RAW NOTES:\n{raw_content}\n"
                
                model = genai.GenerativeModel(
                    model_name="gemini-2.5-flash",
                    system_instruction="You are a data formatting assistant. Output ONLY valid markdown. Do not wrap in ```markdown if not needed."
                )
                resp = model.generate_content(prompt)
                formatted_text = resp.text.strip()
                
                dest_dir = os.path.join(VAULT_ROOT, suggested_folder)
                os.makedirs(dest_dir, exist_ok=True)
                
                new_fname = fname.replace(" - INBOX - ", " - ")
                dest_path = os.path.join(dest_dir, new_fname)
                
                with open(dest_path, "w", encoding="utf-8") as outf:
                    outf.write(formatted_text)
                    
                os.remove(fpath)
                print(f"  -> Finished and moved to: {dest_path}")
        except Exception as e:
            print(f"  [ERROR] Failed to process {fname}: {e}")
            
    if not processed_any:
        print("  -> No approved notes found.")


if __name__ == '__main__':
    vault_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    inbox_path = os.path.join(vault_root, 'Inbox')
    os.makedirs(inbox_path, exist_ok=True)

    print(f"[INBOX_PROCESSOR] Starting up...")
    print(f"  Vault root : {vault_root}")
    print(f"  Inbox      : {inbox_path}")
    print(f"  Staging to : {WIKI_DIR}\n")

    process_existing_files(inbox_path)
    process_approved_notes()
    
    print(f"\n[INBOX_PROCESSOR] Finished processing.")

