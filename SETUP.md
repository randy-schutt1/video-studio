# Video Studio Setup Guide

Complete walkthrough to get your video editing studio running.

## Prerequisites Check

```bash
# Check Python version (3.10+ preferred, 3.9+ works)
python3 --version

# Check FFmpeg
ffmpeg -version

# Check Node.js or Bun
node --version    # or: bun --version
```

## Step 1: Install Missing System Dependencies

### macOS (Homebrew)
```bash
# Install FFmpeg if missing
brew install ffmpeg

# Optional: Install newer Python if on 3.9
brew install python@3.11
```

### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install ffmpeg python3 python3-venv nodejs
```

### Windows (WSL recommended)
```bash
# Use Linux instructions above in WSL2
# Or use Chocolatey:
choco install ffmpeg python nodejs
```

## Step 2: Set Up Python Environment

```bash
cd /Users/randyschutt/projects/video-studio

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# OR: venv\Scripts\activate.bat  (Windows)

# Install video-use dependencies
pip install --upgrade pip
pip install -e video-use/

# Verify installation
python3 -c "import librosa, PIL, numpy; print('✓ All dependencies installed')"
```

## Step 3: Configure Environment Variables

```bash
# Copy example .env
cp .env.example .env

# Edit .env and add your ElevenLabs API key
# Get key from: https://elevenlabs.io/app/api-keys
nano .env
```

**.env contents:**
```env
ELEVENLABS_API_KEY=sk_your_actual_key_here
VIDEO_OUTPUT_QUALITY=1080p
VIDEO_OUTPUT_BITRATE=8000k
FFMPEG_THREADS=4
```

## Step 4: Set Up Node/Bun for HyperFrames

```bash
cd /Users/randyschutt/projects/video-studio/hyperframes

# Using Bun (recommended, faster)
curl -fsSL https://bun.sh/install | bash
bun install

# OR using npm
npm install

# Verify installation
bun --version  # or npm --version
```

## Step 5: Verify Everything Works

```bash
cd /Users/randyschutt/projects/video-studio

# Test Python environment
source venv/bin/activate
python3 -c "
from helpers.transcribe import transcribe
print('✓ video-use helpers loaded')
"

# Test FFmpeg
ffmpeg -version | head -1
# Output: ffmpeg version ...

# Test HyperFrames
cd hyperframes
bun --version || npm --version
cd ..

# Test directory structure
ls -la videos/
# Should show: raw/, edit/, templates/
```

**If all checks pass:** You're ready to edit videos!

## Step 6: Create Your First Project

```bash
# Copy SKILL.md to Claude Code skills directory
mkdir -p ~/.claude/skills/video-studio
cp SKILL.md ~/.claude/skills/video-studio/
cp -r video-use/helpers ~/.claude/skills/video-studio/

# Or: Link the entire project
ln -s /Users/randyschutt/projects/video-studio ~/.claude/skills/video-studio
```

## Step 7: Record a Test Video

1. Record a 1-minute talking head video using your phone, webcam, or screen recorder
2. Save it as: `/Users/randyschutt/projects/video-studio/videos/raw/test_video.mp4`
3. Open Claude Code and start a new session in `/Users/randyschutt/projects/video-studio/`
4. Chat:

```
"I've uploaded a test video to videos/raw/test_video.mp4. 
 Please transcribe it and show me the packed transcript."
```

The system will:
- Transcribe the video using ElevenLabs
- Pack the transcript into phrase-level markdown
- Show you the timeline
- Be ready for editing instructions

## Troubleshooting

### "ModuleNotFoundError: No module named 'librosa'"
```bash
# Make sure venv is activated
source venv/bin/activate

# Reinstall dependencies
pip install -e video-use/
```

### "ffmpeg not found"
```bash
# macOS
brew install ffmpeg

# Linux
sudo apt-get install ffmpeg

# Windows (WSL)
sudo apt-get install ffmpeg

# Verify
which ffmpeg
```

### "ELEVENLABS_API_KEY not found"
- Create `.env` file in project root
- Get API key from https://elevenlabs.io/app/api-keys
- Add: `ELEVENLABS_API_KEY=sk_your_key_here`

### "Bun/Node not found"
```bash
# Install Bun
curl -fsSL https://bun.sh/install | bash

# Or install Node via Homebrew
brew install node
```

### "Python version too old"
Video-use requires Python 3.10+. If you have 3.9:
```bash
# macOS: Install Python 3.11
brew install python@3.11

# Then use it explicitly
python3.11 -m venv venv
source venv/bin/activate
python3.11 -m pip install -e video-use/
```

## Next Steps

1. Read [SKILL.md](./SKILL.md) for editing workflow
2. Upload a video to `videos/raw/`
3. Chat with Claude: `"Edit this video. Remove filler, add title, apply warm grade."`
4. Check output in `videos/edit/final.mp4`

## Getting Help

- **video-use issues:** See https://github.com/browser-use/video-use/issues
- **HyperFrames issues:** See https://github.com/heygen-com/hyperframes
- **Local troubleshooting:** Run `make debug` (if Makefile exists) or check logs in `videos/edit/`

