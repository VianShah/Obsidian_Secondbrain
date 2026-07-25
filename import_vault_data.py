import os
import zipfile
import sys

VAULT_ROOT = os.path.dirname(os.path.abspath(__file__))
ZIP_FILE_NAME = "vault_data_export.zip"

if len(sys.argv) > 1:
    ZIP_PATH = os.path.abspath(sys.argv[1])
else:
    ZIP_PATH = os.path.join(VAULT_ROOT, ZIP_FILE_NAME)

def import_archive():
    if not os.path.exists(ZIP_PATH):
        print(f"[ERROR] Could not find zip file at: {ZIP_PATH}")
        print(f"Usage: python import_vault_data.py [/path/to/vault_data_export.zip]")
        sys.exit(1)

    print(f"[IMPORT] Extracting content data from: {ZIP_PATH}")
    print(f"[IMPORT] Target Vault Location  : {VAULT_ROOT}")

    extracted_count = 0
    with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
        for member in zip_ref.infolist():
            zip_ref.extract(member, VAULT_ROOT)
            extracted_count += 1

    print("\n============================================================")
    print("[SUCCESS] Import Complete!")
    print(f"Restored {extracted_count} files/folders into your vault.")
    print("============================================================")
    print("\nIf you are on macOS, run './setup_macos.sh' to finish configuring Python dependencies!")

if __name__ == "__main__":
    import_archive()
