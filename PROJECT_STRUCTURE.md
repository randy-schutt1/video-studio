# Video Studio - Complete Project Structure

Your video editing studio is now fully set up with this directory structure:

```
/Users/randyschutt/projects/video-studio/
│
├── 📖 Documentation
│   ├── README.md                    ← Start here: Project overview
│   ├── SKILL.md                     ← Main workflow & conversational commands
│   ├── SETUP.md                     ← Detailed installation guide
│   ├── HELPERS_REFERENCE.md         ← Low-level Python API reference
│   ├── PROJECT_STRUCTURE.md         ← This file
│   └── .env.example                 ← Template (copy to .env and add API key)
│
├── 🎬 Editing Pipeline (video-use)
│   └── video-use/
│       ├── SKILL.md                 ← Core production rules & editing craft
│       ├── helpers/                 ← Python editing scripts
│       │   ├── transcribe.py        ← ElevenLabs transcription (word timestamps)
│       │   ├── pack_transcripts.py  ← Convert to phrase-level markdown
│       │   ├── render.py            ← Core rendering (12 hard rules)
│       │   ├── grade.py             ← Color grading (presets + custom)
│       │   ├── timeline_view.py     ← Visual preview generation
│       │   └── transcribe_batch.py  ← Parallel transcription
│       ├── skills/
│       │   └── manim-video/         ← Mathematical animation skill (optional)
│       ├── pyproject.toml           ← Python dependencies
│       └── README.md
│
├── 🎨 Motion Graphics (hyperframes)
│   └── hyperframes/
│       ├── packages/
│       │   ├── producer/            ← Full rendering pipeline
│       │   ├── core/                ← Compiler & runtime
│       │   ├── engine/              ← Puppeteer + FFmpeg interface
│       │   └── studio/              ← Visual composition UI (optional)
│       ├── CLAUDE.md                ← Agent integration guide
│       ├── package.json
│       └── README.md
│
├── 💾 Working Directory
│   └── videos/
│       ├── raw/                     ← INPUT: Place your video files here
│       │   └── (your_video.mp4)
│       │
│       ├── edit/                    ← Working files & output
│       │   ├── project.md           ← Session memory (editing log)
│       │   ├── transcripts/         ← Cached Scribe output
│       │   │   └── your_video.json
│       │   ├── takes_packed.md      ← Phrase-level markdown
│       │   ├── edl.json             ← Edit Decision List
│       │   ├── animations/          ← Generated graphics
│       │   │   ├── title_card_01.mp4
│       │   │   ├── lower_third_01.mp4
│       │   │   └── ...
│       │   ├── final.mp4            ← OUTPUT: Final edited video
│       │   └── (intermediate files)
│       │
│       └── templates/               ← Motion graphics HTML templates
│           ├── title_card.html      ← Full-screen opening titles
│           ├── lower_third.html     ← Speaker name + credentials
│           ├── highlight_box.html   ← Animated text emphasis
│           ├── transition_fade.html ← Fade transition
│           ├── transition_wipe.html ← Wipe effect
│           └── end_screen.html      ← Subscribe/follow overlay
│
├── ⚙️ Configuration
│   ├── .claude/
│   │   └── settings.json            ← Claude Code configuration
│   ├── .env                         ← Environment variables (create from .env.example)
│   │   └── ELEVENLABS_API_KEY=sk_...
│   └── venv/                        ← Python virtual environment
│
├── 🚀 Setup & Scripts
│   └── setup.sh                     ← One-command installation script
│
└── 📦 Package Management
    ├── venv/                        ← Python virtualenv
    │   └── lib/python3.9/site-packages/
    │       ├── librosa/
    │       ├── PIL/
    │       ├── numpy/
    │       └── ...
    └── hyperframes/node_modules/    ← Node.js dependencies
        └── (bun/npm packages)
```

---

## Key Directories Explained

### `videos/raw/` — INPUT
**Your raw video files go here.** Upload:
- Talking head videos (single camera)
- Screen recordings + voiceover
- Multi-take recordings
- Interview footage
- Tutorial walkthroughs

Supported formats: MP4, MOV, AVI, WebM (anything FFmpeg handles)

### `videos/edit/` — WORKING & OUTPUT
**All processing happens here. Key files:**

| File | Purpose |
|------|---------|
| `project.md` | Session memory (editing decisions, history) |
| `transcripts/` | Cached Scribe API output (word-level timestamps) |
| `takes_packed.md` | Phrase-level markdown (LLM-readable) |
| `edl.json` | Edit Decision List (defines all edits) |
| `animations/` | Generated graphics (title cards, overlays) |
| `final.mp4` | **Your finished video** ← Download this |

### `videos/templates/` — MOTION GRAPHICS
**HTML/CSS/JS templates for animated overlays:**
- Edit these to customize graphics
- Use GSAP library for animations
- Render to video via HyperFrames

---

## Files You'll Use Most

### 1. **SKILL.md** — The Main Manual
Your go-to reference for:
- Conversational editing commands ("remove filler", "add title", "apply grade")
- Workflow examples (talking head, multi-take, tutorial)
- Available helper functions
- Hard production rules

**Read this first.**

### 2. **SETUP.md** — Installation Guide
Step-by-step setup including:
- System requirements check
- Python environment setup
- ElevenLabs API configuration
- Troubleshooting

**Use if something breaks during setup.**

### 3. **HELPERS_REFERENCE.md** — Low-Level API
Technical reference for:
- Python helper functions (`transcribe.py`, `render.py`, etc.)
- ElevenLabs API details
- FFmpeg command reference
- Advanced usage tips

**Use if building custom workflows.**

### 4. **video-use/SKILL.md** — Production Rules
The original video-use skill with:
- 12 hard production rules (never broken)
- Editing craft principles
- Technical details of the rendering pipeline

**Reference for professional output quality.**

### 5. **.env** — Configuration
Your private configuration:
```env
ELEVENLABS_API_KEY=sk_your_actual_key_here
VIDEO_OUTPUT_QUALITY=1080p
VIDEO_OUTPUT_BITRATE=8000k
FFMPEG_THREADS=4
```

**Create this file** from `.env.example` and add your API key.

---

## Typical Editing Workflow

```
1. Record video
   └─> Save to: videos/raw/my_video.mp4

2. Upload and chat with Claude:
   └─> "Transcribe this video"
   └─> System: Calls transcribe.py → ElevenLabs API
   └─> Output: videos/edit/transcripts/my_video.json

3. Continue chatting:
   └─> "Pack the transcript and show me the timeline"
   └─> System: Calls pack_transcripts.py
   └─> Output: videos/edit/takes_packed.md

4. Provide editing instructions:
   └─> "Remove all filler words, apply warm grade, add subtitles"
   └─> System: Generates EDL (edl.json)

5. Render and verify:
   └─> System: Calls render.py
   └─> Self-eval checks quality
   └─> Output: videos/edit/final.mp4 ✓

6. Optional: Add graphics
   └─> "Add title card 'My Video' at start"
   └─> System: Renders graphics, composites into video
   └─> Output: videos/edit/final.mp4 (updated)
```

---

## File Ownership & Permissions

### You Should Edit:
- `.env` — Add your API key
- `videos/templates/*.html` — Customize motion graphics
- `videos/edit/project.md` — Add notes, edit log (optional)

### Don't Edit (managed by the pipeline):
- `video-use/helpers/` — Core editing code
- `hyperframes/` — Motion graphics engine
- `videos/edit/transcripts/` — API cache
- `videos/edit/edl.json` — Auto-generated

### Auto-Generated (ignore):
- `venv/` — Python virtual environment
- `hyperframes/node_modules/` — Node.js packages
- `.git/` — Git repositories

---

## System Requirements Summary

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| Python | 3.9 | 3.10+ |
| FFmpeg | 4.x | Latest |
| Node.js/Bun | 20.x | 22+ |
| RAM | 4GB | 8GB+ |
| Disk (per project) | 500MB | 2GB+ |

---

## Next Steps

1. **Read [README.md](./README.md)** — Project overview
2. **Follow [SETUP.md](./SETUP.md)** — Complete installation
3. **Read [SKILL.md](./SKILL.md)** — Learn editing commands
4. **Record a test video** and place in `videos/raw/`
5. **Chat with Claude:** `"Transcribe and pack my video"`
6. **Start editing!** `"Remove filler, add subtitles, apply warm grade"`

---

## Quick Reference: Common Commands

```
# Transcription
"Transcribe my video"
"Show me the packed transcript"

# Editing
"Remove all filler words"
"Tighten the intro to 10 seconds"
"Apply warm cinematic grade"

# Graphics
"Add title card 'My Video' at 0:05"
"Create a lower third with my name"
"Add fade transitions between clips"

# Session
"Load project.md and show editing history"
"Save this edit session"
"Continue where we left off"
```

---

**Ready to edit?** Start with [SETUP.md](./SETUP.md) then jump into [SKILL.md](./SKILL.md).

🎬 Happy editing!

