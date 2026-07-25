import os
import zipfile
from datetime import datetime

VAULT_ROOT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_ZIP = os.path.join(VAULT_ROOT, "vault_data_export.zip")

INCLUDE_DIRS = [
    "1_Team_Ops",
    "2_Business_Ops",
    "Company Wiki",
    "Ideas",
    "Inbox",
    "Inputs",
    "Reading Notes",
    "Logs",
    "Meetings",
    "Sales",
    "Customers"
]

EXTRA_FILES = [
    os.path.join("3_System", "3.3_Assets", "Scripts", "sync", ".env"),
    os.path.join("3_System", "3.3_Assets", "Scripts", "sync", "sync_state.json")
]

EXCLUDE_EXTENSIONS = {".pyc", ".git"}
EXCLUDE_DIRS = {"__pycache__", ".venv", ".git"}

def create_export_archive():
    print(f"[EXPORT] Starting Vault Content Export from: {VAULT_ROOT}")
    count = 0
    total_size = 0

    with zipfile.ZipFile(OUTPUT_ZIP, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 1. Zip data directories
        for folder_name in INCLUDE_DIRS:
            folder_path = os.path.join(VAULT_ROOT, folder_name)
            if not os.path.exists(folder_path):
                continue
            
            for root, dirs, files in os.walk(folder_path):
                dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    if ext in EXCLUDE_EXTENSIONS or file == ".gitkeep" or file == "vault_data_export.zip":
                        continue
                    
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, VAULT_ROOT)
                    zipf.write(full_path, rel_path)
                    count += 1
                    total_size += os.path.getsize(full_path)

        # 2. Zip configuration & environment files if present
        for extra_rel in EXTRA_FILES:
            extra_full = os.path.join(VAULT_ROOT, extra_rel)
            if os.path.isfile(extra_full):
                zipf.write(extra_full, extra_rel)
                count += 1
                total_size += os.path.getsize(extra_full)

    mb_size = round(total_size / (1024 * 1024), 2)
    print("\n============================================================")
    print(f"[SUCCESS] Export Successful!")
    print(f"File Created  : {OUTPUT_ZIP}")
    print(f"Files Archived: {count}")
    print(f"Archive Size   : {mb_size} MB")
    print("============================================================")
    print("\nHow to transfer to your new laptop:")
    print("1. Copy 'vault_data_export.zip' to your new laptop (AirDrop, USB, Google Drive, or SCP).")
    print("2. In your cloned repository on the new laptop, run:")
    print("   python import_vault_data.py")

if __name__ == "__main__":
    create_export_archive()
