# Video Studio - Conversational Video Editing

**Edit videos by talking to Claude.** A complete video editing pipeline that removes filler words, applies color grading, and generates motion graphics through conversational prompts.

```
Raw Video → Transcription → Editing Decisions → Rendering → Motion Graphics → Final Output
```

## Features

✅ **Transcript-Driven Editing** — Reads word-level timestamps, not video frames  
✅ **Conversational Interface** — Chat-based editing ("remove filler", "add title", "apply grade")  
✅ **Filler Word Removal** — Automatic detection and removal of umm, uh, false starts  
✅ **Word-Boundary Precision** — Cuts snap exactly to word boundaries (no mid-word audio artifacts)  
✅ **Audio Processing** — 30ms fades at every cut, no pops or clipping  
✅ **Color Grading** — Per-segment presets (warm, neutral, cinematic) or custom grades  
✅ **Subtitles** — Automatic burned-in captions with customizable styling  
✅ **Motion Graphics** — HTML/CSS/JS-based overlays (title cards, lower thirds, highlights)  
✅ **Self-Evaluation** — Automatic verification catches and fixes rendering errors  
✅ **Session Memory** — Persist editing decisions across editing sessions  

## Quick Start

```bash
# 1. Setup (one time)
cd /Users/randyschutt/projects/video-studio
bash setup.sh  # or follow SETUP.md

# 2. Upload a video
cp your_video.mp4 videos/raw/

# 3. Edit via chat
# Open Claude Code and chat:
# "Remove filler words, add title, apply warm grade"

# 4. Get output
# Result: videos/edit/final.mp4
```

## Architecture

### Core Components

| Component | Purpose | Tech |
|-----------|---------|------|
| **video-use** | Transcript-driven editing engine | Python, FFmpeg |
| **hyperframes** | Motion graphics rendering | TypeScript, Node.js/Bun |
| **ElevenLabs Scribe** | Transcription & speaker diarization | API (external) |

### Pipeline Stages

1. **Transcription** (video-use/helpers/transcribe.py)
   - Sends audio to ElevenLabs Scribe API
   - Gets word-level timestamps + speaker labels
   - Cached for efficiency

2. **Packing** (video-use/helpers/pack_transcripts.py)
   - Converts transcript to phrase-level markdown
   - Identifies silence, speaker changes, audio events
   - Creates human-readable decision artifact

3. **Editing** (Conversational, your chat)
   - You describe what to edit
   - Claude generates Edit Decision List (EDL)
   - Specifies cuts, grades, overlays, subtitles

4. **Rendering** (video-use/helpers/render.py)
   - Extracts segments with word-boundary cuts
   - Applies color grades and audio fades
   - Overlays graphics (HyperFrames output)
   - Burns subtitles (last step)

5. **Self-Evaluation** (render.py built-in)
   - Checks audio for pops/clipping
   - Verifies visual continuity at cuts
   - Validates subtitle timing
   - Re-renders if issues found (max 3 passes)

## Usage Examples

### Example 1: Quick Polish
```
You: "I recorded a 10-minute talk. Remove filler words and add subtitles."

System: ✓ Removes all umm, uh, false starts
         ✓ Applies consistent color grade
         ✓ Burns in subtitles
         ✓ Output: 7:30 final video
```

### Example 2: Multi-Take Best-Of
```
You: "I have 5 takes of my script. Pick the best delivery of each sentence."

System: ✓ Analyzes all 5 transcripts
         ✓ Identifies best takes per section
         ✓ Assembles final composite
         ✓ Output: Seamless best-of-5 video
```

### Example 3: Tutorial with Graphics
```
You: "Add animated title cards: 'Step 1: Setup', 'Step 2: Configure', etc."

System: ✓ Renders title cards with GSAP animations
         ✓ Times them to your script
         ✓ Composites into main video
         ✓ Output: Professional tutorial video
```

## Directory Structure

```
video-studio/
├── SKILL.md                    # Main workflow & commands
├── SETUP.md                    # Installation guide
├── README.md                   # This file
│
├── video-use/                  # Core editing engine
│   ├── SKILL.md               # Production rules & editing craft
│   ├── helpers/               # Python scripts
│   │   ├── transcribe.py      # ElevenLabs integration
│   │   ├── pack_transcripts.py # Phrase-level packing
│   │   ├── render.py          # Core rendering (12 hard rules)
│   │   ├── grade.py           # Color grading
│   │   └── timeline_view.py   # Visual previews
│   └── pyproject.toml
│
├── hyperframes/                # Motion graphics rendering
│   ├── packages/producer/     # Full rendering pipeline
│   ├── packages/studio/       # Visual editor (optional)
│   └── package.json
│
├── videos/                     # Project workspace
│   ├── raw/                   # Input videos
│   ├── edit/                  # Working files
│   │   ├── project.md         # Session memory
│   │   ├── transcripts/       # Cached Scribe output
│   │   ├── edl.json          # Edit Decision List
│   │   ├── animations/        # Generated graphics
│   │   └── final.mp4          # Output
│   └── templates/             # HyperFrames HTML templates
│
├── .claude/                    # Claude Code config
│   └── settings.json
│
├── .env                        # ElevenLabs API key (create from .env.example)
└── .env.example               # Template

```

## Conversational Commands

| Command | Example |
|---------|---------|
| **Filler Removal** | "Remove all filler words (umm, uh, ah)" |
| **Pacing** | "Tighten the intro to 10 seconds" |
| **Grades** | "Apply warm cinematic grade" |
| **Titles** | "Add title card 'Chapter 1' at 0:05" |
| **Overlays** | "Add lower third with my name throughout" |
| **Audio** | "Remove 3-second silence at 2:15" |
| **Subtitles** | "Burn in subtitles, uppercase, 2-word chunks" |
| **Takes** | "Use best delivery of each sentence from 3 takes" |

See [SKILL.md](./SKILL.md) for complete command reference.

## System Requirements

- **Python 3.10+** (3.9 works with caution)
- **FFmpeg 4.x+** (video encoding)
- **Node.js 22+ or Bun** (HyperFrames)
- **ElevenLabs API key** (transcription, free trial available)
- **2GB+ disk space** per project (for intermediate renders)

## Installation

```bash
# See SETUP.md for detailed instructions
bash setup.sh
```

Or manual setup:
```bash
# 1. Python environment
python3 -m venv venv && source venv/bin/activate
pip install -e video-use/

# 2. Configure ElevenLabs API
cp .env.example .env
# Edit .env, add your API key

# 3. Install Node/Bun
cd hyperframes && bun install && cd ..

# 4. Verify
source venv/bin/activate && python3 -c "import librosa; print('✓')"
ffmpeg -version | head -1
bun --version
```

## Workflow

1. **Record** — Capture raw video (talking head, tutorial, interview, etc.)
2. **Upload** — Place in `videos/raw/`
3. **Transcribe** — Claude runs ElevenLabs transcription (cached)
4. **Review** — See packed transcript with word timings
5. **Edit** — Chat your editing instructions
6. **Render** — System generates final video + self-evaluates
7. **Iterate** — Refine until happy (decisions saved in project.md)
8. **Export** — Final output in `videos/edit/final.mp4`

## Motion Graphics

HyperFrames enables HTML/CSS/JS video generation. Pre-built templates:

| Template | Use |
|----------|-----|
| `title_card.html` | Full-screen opening titles |
| `lower_third.html` | Speaker name + credentials |
| `highlight_box.html` | Animated text emphasis |
| `transition_fade.html` | Smooth fade transitions |
| `transition_wipe.html` | Directional wipe effect |
| `end_screen.html` | Subscribe/follow call-to-action |

See `videos/templates/` for examples. Customize with GSAP animations.

## Advanced Features

### Session Persistence
Your editing decisions persist in `videos/edit/project.md`:
```markdown
## Editing Log
- Removed 12 filler words
- Applied warm grade to intro
- Added 3 title cards
- Status: Ready to export
```

Resume multi-week projects: `"Load project.md and show editing history"`

### Parallel Rendering
Generate multiple graphics simultaneously:
```
System: Rendering 5 title cards in parallel...
        [Card 1, Card 2, Card 3, Card 4, Card 5]
        ✓ All done in ~2 minutes (fastest card time)
```

### Self-Evaluation Loop
After rendering:
- Checks audio boundaries for pops
- Verifies visual continuity
- Validates subtitle timing
- Re-renders if issues found (max 3 passes)
- Only shows you final output if all checks pass

## Troubleshooting

**"ElevenLabs API key not working"**
- Get key from https://elevenlabs.io/app/api-keys
- Add to .env: `ELEVENLABS_API_KEY=sk_...`
- Restart Claude Code session

**"FFmpeg not found"**
- macOS: `brew install ffmpeg`
- Linux: `sudo apt-get install ffmpeg`
- Verify: `ffmpeg -version`

**"Render quality looks wrong"**
- Check `.env` settings: `VIDEO_OUTPUT_QUALITY`, `VIDEO_OUTPUT_BITRATE`
- Run self-eval: `"Self-evaluate this render and show any issues"`

**"Out of memory / slow rendering"**
- Reduce FFMPEG_THREADS in .env
- Render shorter clips individually
- Check available disk space

See [SETUP.md](./SETUP.md) for more troubleshooting.

## Performance

Typical benchmarks (1080p H.264):

| Task | Time |
|------|------|
| Transcribe 10 min video | 3-5 min |
| Pack transcript | <1 min |
| Render 10 min video (with filler removal) | 5-10 min |
| Render title card (HyperFrames) | 30-60 sec |
| Full pipeline (10 min + graphics) | 20-30 min |

Times vary by:
- Video resolution (4K slower)
- Audio complexity
- Number of edits
- Graphics complexity
- System CPU/disk speed

## Costs

- **ElevenLabs Transcription** — Usage-based credits (~$0.30/hour transcribed)
- **Video-use & HyperFrames** — Free & open source
- **No per-render fees** — Run unlimited times

## Next Steps

1. Follow [SETUP.md](./SETUP.md) to install
2. Record a test video (1-2 minutes)
3. Upload to `videos/raw/`
4. Chat: `"Transcribe and show me the packed transcript"`
5. Then: `"Remove filler words, apply warm grade, add subtitles"`
6. Review output in `videos/edit/final.mp4`

## Resources

- **video-use** — https://github.com/browser-use/video-use
- **HyperFrames** — https://github.com/heygen-com/hyperframes
- **ElevenLabs** — https://elevenlabs.io
- **GSAP Animation** — https://gsap.com (for custom graphics)

## License

- **This project** — Your own setup
- **video-use** — (Check repo for license)
- **HyperFrames** — Apache 2.0
- **Code you write** — Yours

---

**Ready to edit?** Start with [SETUP.md](./SETUP.md) then read [SKILL.md](./SKILL.md).

