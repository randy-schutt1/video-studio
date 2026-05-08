#!/bin/bash

# Video Studio Setup Script
# One-command installation for the video editing pipeline

set -e  # Exit on error

echo "🎬 Video Studio Setup"
echo "===================="
echo ""

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check prerequisites
echo "📋 Checking prerequisites..."

# Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 not found${NC}"
    echo "  Install: brew install python3 (macOS) or apt-get install python3 (Linux)"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Python $PYTHON_VERSION${NC}"

# FFmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo -e "${RED}✗ FFmpeg not found${NC}"
    echo "  Install: brew install ffmpeg (macOS) or apt-get install ffmpeg (Linux)"
    exit 1
fi

FFMPEG_VERSION=$(ffmpeg -version 2>&1 | head -1 | cut -d' ' -f3)
echo -e "${GREEN}✓ FFmpeg $FFMPEG_VERSION${NC}"

# Node or Bun
if command -v bun &> /dev/null; then
    BUN_VERSION=$(bun --version)
    echo -e "${GREEN}✓ Bun $BUN_VERSION${NC}"
    NPM_CMD="bun"
elif command -v npm &> /dev/null; then
    NPM_VERSION=$(npm --version)
    echo -e "${GREEN}✓ npm $NPM_VERSION${NC}"
    NPM_CMD="npm"
else
    echo -e "${RED}✗ Node.js/Bun not found${NC}"
    echo "  Install: brew install node (macOS) or apt-get install nodejs (Linux)"
    echo "  Or: curl -fsSL https://bun.sh/install | bash"
    exit 1
fi

echo ""
echo "📦 Setting up Python environment..."

# Create virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment exists${NC}"
fi

# Activate and install dependencies
source venv/bin/activate

echo "📚 Installing Python dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -e video-use/ > /dev/null 2>&1
echo -e "${GREEN}✓ video-use dependencies installed${NC}"

# Verify Python imports
python3 << 'EOF'
try:
    import librosa
    import PIL
    import numpy
    print(f"\033[0;32m✓ All Python dependencies verified\033[0m")
except ImportError as e:
    print(f"\033[0;31m✗ Missing dependency: {e}\033[0m")
    exit(1)
EOF

echo ""
echo "🎨 Setting up HyperFrames..."

cd hyperframes

if [ "$NPM_CMD" = "bun" ]; then
    bun install > /dev/null 2>&1
    echo -e "${GREEN}✓ HyperFrames dependencies installed (Bun)${NC}"
else
    npm install > /dev/null 2>&1
    echo -e "${GREEN}✓ HyperFrames dependencies installed (npm)${NC}"
fi

cd ..

echo ""
echo "📁 Creating directories..."

# Create work directories
mkdir -p videos/raw
mkdir -p videos/edit/transcripts
mkdir -p videos/edit/animations
mkdir -p videos/templates
echo -e "${GREEN}✓ Work directories created${NC}"

echo ""
echo "⚙️  Environment configuration..."

# Check for .env
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${YELLOW}! .env created from template${NC}"
        echo -e "${YELLOW}  Please edit .env and add your ELEVENLABS_API_KEY${NC}"
    fi
else
    echo -e "${GREEN}✓ .env already configured${NC}"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 Next steps:"
echo "   1. Edit .env and add your ElevenLabs API key"
echo "      Get key: https://elevenlabs.io/app/api-keys"
echo "   2. Record a test video (1-2 minutes)"
echo "   3. Copy to: videos/raw/test_video.mp4"
echo "   4. Chat with Claude: 'Transcribe and show me the packed transcript'"
echo "   5. Try editing: 'Remove filler words, add subtitles, apply warm grade'"
echo ""
echo "📖 Documentation:"
echo "   - README.md     — Project overview"
echo "   - SKILL.md      — Editing workflows & commands"
echo "   - SETUP.md      — Detailed setup guide"
echo ""
echo "Happy editing! 🎬"
