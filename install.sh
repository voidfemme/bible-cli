#!/bin/bash
# Installation script for Bible CLI
# This script installs the bible command globally

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="$HOME/.local/bin"
VENV_DIR="$HOME/.local/share/bible-cli"

echo "🔧 Installing Bible CLI..."

# Create directories if they don't exist
mkdir -p "$INSTALL_DIR"
mkdir -p "$(dirname "$VENV_DIR")"

# Create virtual environment in user's local directory
echo "📦 Setting up virtual environment..."
python3 -m venv "$VENV_DIR"

# Install dependencies
echo "⬇️  Installing dependencies..."
"$VENV_DIR/bin/pip" install --upgrade pip
"$VENV_DIR/bin/pip" install -r "$SCRIPT_DIR/requirements.txt"

# Create the executable script
echo "🔗 Creating bible command..."
cat > "$INSTALL_DIR/bible" << EOF
#!/bin/bash
# Bible CLI launcher script
export PYTHONPATH="$SCRIPT_DIR/src:\$PYTHONPATH"
exec "$VENV_DIR/bin/python" "$SCRIPT_DIR/src/bible_cli.py" "\$@"
EOF

# Make it executable
chmod +x "$INSTALL_DIR/bible"

# Check if ~/.local/bin is in PATH
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo ""
    echo "⚠️  Note: $HOME/.local/bin is not in your PATH"
    echo "   Add this line to your ~/.bashrc or ~/.zshrc:"
    echo "   export PATH=\"\$HOME/.local/bin:\$PATH\""
    echo ""
    echo "   Then run: source ~/.bashrc (or restart your terminal)"
    echo ""
fi

echo "✅ Installation complete!"
echo ""
echo "📖 Usage examples:"
echo "   bible \"John 3:16\""
echo "   bible \"psalm 23\" --format json"
echo "   bible \"genesis 1:1\" --hebrew"
echo "   bible --help"
echo ""
echo "🔍 For more examples, see: https://github.com/voidfemme/bible-cli"