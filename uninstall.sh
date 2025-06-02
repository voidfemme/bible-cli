#!/bin/bash
# Uninstall script for Bible CLI

set -e

INSTALL_DIR="$HOME/.local/bin"
VENV_DIR="$HOME/.local/share/bible-cli"

echo "🗑️  Uninstalling Bible CLI..."

# Remove the executable
if [ -f "$INSTALL_DIR/bible" ]; then
    rm "$INSTALL_DIR/bible"
    echo "   Removed bible command"
fi

# Remove virtual environment
if [ -d "$VENV_DIR" ]; then
    rm -rf "$VENV_DIR"
    echo "   Removed virtual environment"
fi

echo "✅ Bible CLI uninstalled successfully!"
echo ""
echo "Note: If you added ~/.local/bin to your PATH for this program,"
echo "      you may want to remove that line from your shell config."