#!/usr/bin/env bash

# ==============================================================================
# Predixion AI - Obsidian Second Brain (macOS Initial Setup Script)
# ==============================================================================

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
VAULT_ROOT="$SCRIPT_DIR"

echo "============================================================"
echo "🚀 Initializing Predixion AI Second Brain on macOS"
echo "Vault Directory: $VAULT_ROOT"
echo "============================================================"

# 1. Check Python 3 installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: python3 is not installed. Please install Python 3 using Homebrew: 'brew install python'"
    exit 1
fi

PYTHON_BIN="$(which python3)"
echo "✅ Found Python 3: $PYTHON_BIN"

# 2. Setup Virtual Environment
VENV_DIR="$VAULT_ROOT/.venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "📦 Creating virtual environment at .venv..."
    python3 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"
echo "✅ Virtual environment activated."

# 3. Install Dependencies
REQ_FILE="$VAULT_ROOT/3_System/3.3_Assets/Scripts/sync/requirements.txt"
if [ -f "$REQ_FILE" ]; then
    echo "📥 Installing required Python dependencies..."
    pip install --upgrade pip
    pip install -r "$REQ_FILE"
    echo "✅ Python dependencies installed."
fi

# 4. Setup Environment File (.env)
ENV_FILE="$VAULT_ROOT/3_System/3.3_Assets/Scripts/sync/.env"
ENV_EXAMPLE="$VAULT_ROOT/3_System/3.3_Assets/Scripts/sync/.env.example"

if [ ! -f "$ENV_FILE" ]; then
    if [ -f "$ENV_EXAMPLE" ]; then
        echo "📝 Creating .env from template..."
        cp "$ENV_EXAMPLE" "$ENV_FILE"
    else
        echo "📝 Creating new .env configuration..."
        cat <<EOT > "$ENV_FILE"
# Obsidian Intelligence System - Environment Variables
GEMINI_API_KEY=your_gemini_api_key_here
SLACK_USER_TOKEN=your_slack_user_token_here
SLACK_CHANNELS=notice-board,water-cooler,end-of-day-reporting,founders-office
GMAIL_USER=your_email@gmail.com
GMAIL_APP_PASSWORD=your_gmail_app_password_here
VAULT_ROOT=$VAULT_ROOT
MAX_ATTACHMENT_SIZE_MB=25
EOT
    fi
    echo "⚠️  Please update your API keys in: $ENV_FILE"
else
    echo "✅ Found existing .env file."
fi

# 5. Make helper scripts executable
chmod +x "$VAULT_ROOT/setup_macos.sh" 2>/dev/null || true

echo ""
echo "============================================================"
echo "🎉 Setup Complete!"
echo "============================================================"
echo "Next Steps:"
echo "1. Configure your API keys in: 3_System/3.3_Assets/Scripts/sync/.env"
echo "2. See 3_System/3.3_Assets/Scripts/sync/mac_scheduling_setup.md to enable crontab background sync."
echo "============================================================"
