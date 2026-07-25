import os
import json
import urllib.request
import zipfile
import io
import subprocess

vaults = [
    r"C:\Users\Vian C S SHAH\Desktop\Obsidian"
]

plugins = {
    "dataview": "blacksmithgu/obsidian-dataview",
    "templater-obsidian": "SilentVoid13/Templater",
    "obsidian-git": "denolehov/obsidian-git",
    "quickadd": "chhoumann/quickadd",
    "calendar": "liamcain/obsidian-calendar-plugin"
}

def download_plugin(repo, plugin_id, plugin_dir):
    print(f"Downloading {plugin_id} from {repo}...")
    api_url = f"https://api.github.com/repos/{repo}/releases/latest"
    try:
        req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
        
        os.makedirs(plugin_dir, exist_ok=True)
        
        for asset in data.get('assets', []):
            name = asset['name']
            if name in ['main.js', 'manifest.json', 'styles.css']:
                print(f"  Downloading {name}...")
                req_asset = urllib.request.Request(asset['browser_download_url'], headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req_asset) as f_in:
                    with open(os.path.join(plugin_dir, name), 'wb') as f_out:
                        f_out.write(f_in.read())
            elif name.endswith('.zip') and (plugin_id.lower() in name.lower() or name == f"{plugin_id}.zip"):
                print(f"  Downloading and extracting {name}...")
                req_asset = urllib.request.Request(asset['browser_download_url'], headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req_asset) as f_in:
                    with zipfile.ZipFile(io.BytesIO(f_in.read())) as z:
                        z.extractall(plugin_dir)
                    
    except Exception as e:
        print(f"Failed to download {plugin_id}: {e}")

for vault in vaults:
    print(f"\nSetting up plugins for {os.path.basename(vault)}")
    plugins_dir = os.path.join(vault, ".obsidian", "plugins")
    os.makedirs(plugins_dir, exist_ok=True)
    
    enabled_plugins = []
    
    for plugin_id, repo in plugins.items():
        plugin_path = os.path.join(plugins_dir, plugin_id)
        if not os.path.exists(os.path.join(plugin_path, "main.js")):
            download_plugin(repo, plugin_id, plugin_path)
        else:
            print(f"Plugin {plugin_id} already exists, skipping download.")
        enabled_plugins.append(plugin_id)
        
    community_plugins_file = os.path.join(vault, ".obsidian", "community-plugins.json")
    with open(community_plugins_file, "w") as f:
        json.dump(enabled_plugins, f, indent=2)

print("\nPlugin installation complete!")

print("\nInstalling Python dependencies...")
# Use path relative to this script's location so it works on any device
script_dir = os.path.dirname(os.path.abspath(__file__))
req_path = os.path.join(script_dir, "3_System", "3.3_Assets", "Scripts", "requirements.txt")
try:
    subprocess.check_call(["pip", "install", "-r", req_path])
    print("Dependencies installed successfully!")
except Exception as e:
    print(f"Failed to install dependencies: {e}")

