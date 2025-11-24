#!/bin/bash

# YouTube Multi-LLM System Setup Script

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║        YouTube Multi-LLM Learning System - Setup              ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
echo "🔍 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.8 or higher is required. Found: $python_version"
    exit 1
fi
echo "✓ Python $python_version detected"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists. Skipping..."
else
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip --quiet
echo "✓ pip upgraded"
echo ""

# Install requirements
echo "📥 Installing dependencies..."
pip install -r requirements.txt --quiet
echo "✓ Dependencies installed"
echo ""

# Setup configuration
echo "⚙️  Setting up configuration..."
if [ ! -f "config/.env" ]; then
    cp config/.env.example config/.env
    echo "✓ Created config/.env from template"
    echo ""
    echo "⚠️  IMPORTANT: Edit config/.env with your API keys!"
    echo ""
    echo "Required API keys:"
    echo "  1. OpenAI API Key (ChatGPT) - https://platform.openai.com/api-keys"
    echo "  2. Anthropic API Key (Claude) - https://console.anthropic.com/"
    echo "  3. YouTube Data API Key - https://console.cloud.google.com/"
    echo ""
else
    echo "✓ config/.env already exists"
    echo ""
fi

# Create output directories
echo "📁 Creating output directories..."
mkdir -p outputs
mkdir -p outputs/playlist
mkdir -p outputs/hybrid
mkdir -p examples
echo "✓ Output directories created"
echo ""

# Make CLI executable
echo "🔧 Making CLI executable..."
chmod +x src/cli.py
echo "✓ CLI is executable"
echo ""

# Test configuration
echo "🧪 Testing configuration..."
python3 src/cli.py config-check
echo ""

# Setup complete
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo ""
echo "1. Edit your API keys:"
echo "   nano config/.env"
echo ""
echo "2. Activate virtual environment (if not already active):"
echo "   source venv/bin/activate"
echo ""
echo "3. Test the system:"
echo "   python src/cli.py summary \"https://youtube.com/watch?v=VIDEO_ID\""
echo ""
echo "4. Read the documentation:"
echo "   - docs/GETTING_STARTED.md"
echo "   - docs/BEST_PRACTICES.md"
echo "   - docs/USE_CASES.md"
echo ""
echo "5. Check example scripts:"
echo "   - examples/basic_usage.py"
echo "   - examples/advanced_usage.py"
echo ""
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "Happy learning! 🚀"
echo ""
