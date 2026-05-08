---
name: video-studio
description: Conversational video editing studio - Edit raw videos by chat
---

# Video Studio - Conversational Video Editing Pipeline

**Edit videos by talking to Claude.** Drop a raw video file, describe what you want, and get a polished final edit.

This is a full-stack video editing pipeline combining:
- **video-use** — Core transcript-driven editing (filler removal, audio processing, color grading)
- **HyperFrames** — Motion graphics generation (title cards, overlays, animations)

---

## Quick Start

### 1. Prerequisites
Ensure you have:
- Python 3.10+ (`python3 --version`)
- FFmpeg 4.x+ (`ffmpeg -version`)
- Node.js 22+ or Bun (`node --version`)
- ElevenLabs API key (from https://elevenlabs.io/app/api-keys)

**Install missing dependencies:**
```bash
# macOS
brew install python3 ffmpeg node

# Linux (Ubuntu/Debian)
sudo apt-get install python3 ffmpeg nodejs

# Or use Bun instead of Node
curl -fsSL https://bun.sh/install | bash
```

### 2. Set Up Environment
```bash
cd /Users/randyschutt/projects/video-studio

# Copy and configure .env
cp .env.example .env
# Edit .env and add your ELEVENLABS_API_KEY

# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -e video-use/

# Install HyperFrames dependencies
cd hyperframes
bun install  # or: npm install
cd ..
```

### 3. Upload and Edit
```bash
# Place your raw video in videos/raw/
# Then start chatting:

"Edit this video. Remove filler words, apply warm color grade, add title 'My Video'"
```

The pipeline will:
1. ✓ Transcribe the video with word-level timestamps
2. ✓ Identify filler words and pauses
3. ✓ Generate edit decisions
4. ✓ Render the final video with motion graphics
5. ✓ Self-evaluate and fix any issues

Output: `videos/edit/final.mp4`

---

## Core Editing Workflow

### Phase 1: Transcription
**Input:** Raw video file  
**Output:** Transcript with word-level timestamps and speaker labels

```python
from helpers.transcribe import transcribe

transcripts = transcribe("videos/raw/my_video.mp4")
# Returns: Scribe JSON with word timings, speaker diarization, audio events
```

**What happens:**
- Extracts mono 16kHz audio from video
- Sends to ElevenLabs Scribe API
- Caches result in `videos/edit/transcripts/`
- Marks filler words, pauses, laughter, applause, etc.

### Phase 2: Packing (Phrase-Level Extraction)
**Input:** Raw Scribe transcript  
**Output:** Markdown with phrases, silence gaps, speaker changes

```python
from helpers.pack_transcripts import pack_transcripts

packed = pack_transcripts(transcripts)
# Saves to: videos/edit/takes_packed.md
```

**Why packing matters:**
- Converts 1 hour of video → ~12KB readable markdown
- Groups words into phrases (breaks on silence ≥0.5s or speaker change)
- Makes LLM reasoning efficient and precise

**Example packed output:**
```
## Speaker 1 (Randy)

**Phrase 1** [0:02→0:05] "So today we're going to talk about"
**Phrase 2** [0:05→0:11] "umm, building a video editing pipeline"  ← tagged as filler
**Phrase 3** [0:11→0:16] "using open source tools"
```

### Phase 3: LLM Editing Decisions (Your Chat)
**Input:** Packed transcript + your instructions  
**Output:** Edit Decision List (EDL) in JSON

```
You (chat):
"Remove the filler word 'umm' in phrase 2. Apply warm cinematic grade. 
 Add a title card 'Building a Video Studio' at 0:00 for 3 seconds."

System generates EDL:
{
  "source": "videos/raw/my_video.mp4",
  "segments": [
    {
      "id": "s1",
      "start_phrase": 1,
      "end_phrase": 1,
      "grade": "warm_cinematic",
      "exclude_ranges": [[5, 11]]
    },
    {
      "id": "s2",
      "start_phrase": 2,
      "end_phrase": 3,
      "grade": "warm_cinematic"
    }
  ],
  "overlays": [
    {
      "type": "title_card",
      "text": "Building a Video Studio",
      "start": 0,
      "duration": 3,
      "template": "templates/title_card.html"
    }
  ],
  "subtitles": {"style": "2-word-uppercase", "enabled": true}
}
```

### Phase 4: Rendering
**Input:** EDL + original video  
**Output:** Polished final.mp4

```python
from helpers.render import render

render(edl_path="videos/edit/edl.json")
# Outputs: videos/edit/final.mp4 (1080p, H.264)
```

**What render does:**
- Extracts segments with precise word-boundary cuts
- Applies 30ms audio fades at every cut (eliminates audible pops)
- Applies per-segment color grading (via ffmpeg filters)
- Overlays graphics with frame-accurate PTS shifting
- Burns in subtitles (last step to prevent overlay collisions)
- Encodes to H.264 (or custom codec)

### Phase 5: Self-Evaluation
**Automatic verification:**
- Checks for visual jumps at cut boundaries
- Listens for audio pops or clipping
- Verifies subtitle timing and readability
- Ensures color grades are consistent
- Detects overlay timing misalignments

**If issues found:**
- Auto-fixes and re-renders (up to 3 attempts)
- Only shows you final output if all checks pass

---

## Conversational Editing Commands

Use natural language to edit. Common patterns:

### Filler & Pacing
- "Remove all filler words (umm, uh, ah, like, you know)"
- "Tighten the intro to 10 seconds"
- "Remove long pauses"
- "Speed up the [part about X]"
- "Keep this section, it's important"

### Color & Grading
- "Apply warm cinematic grade"
- "Use neutral punch look"
- "Auto-grade for consistency"
- "Make it brighter"
- "Reduce saturation"

### Motion Graphics & Titles
- "Add a title card: 'Chapter 1: Introduction' at 0:05"
- "Create lower thirds with my name"
- "Add 'Subscribe' overlay at the end"
- "Highlight important quotes with animation"
- "Add chapter markers throughout"

### Multi-Take Selection
- "I have 3 takes of this script. Pick the best delivery of each sentence"
- "Use take 2 for the intro, take 1 for the body, take 3 for the outro"
- "Blend the best moments from each take"

### Assembly & Composition
- "Combine these 5 clips into one video"
- "Assemble in this order: clip1, clip3, clip5"
- "Add 1-second black transitions between clips"

---

## Motion Graphics with HyperFrames

Generate animated graphics without a GUI:

### Title Card Example
```html
<!-- templates/title_card.html -->
<div style="width: 1920px; height: 1080px; 
            display: flex; align-items: center; justify-content: center;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
  <h1 id="title" style="font-size: 72px; color: white; margin: 0;
                        font-family: 'Arial', sans-serif; font-weight: bold;">
    Building a Video Studio
  </h1>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
<script>
  // Fade in title
  gsap.from("#title", {
    duration: 1,
    opacity: 0,
    y: 50,
    ease: "power2.out"
  });
</script>
```

**Render to video:**
```
"Render this title card for 3 seconds with fade-in animation"

System:
1. Launches HyperFrames with template
2. Renders 90 frames (3 sec @ 30fps) with GSAP animation
3. Outputs: videos/edit/animations/title_card_01.mp4
4. Composites into main edit
```

### Available Templates
Pre-built templates in `videos/templates/`:
- `title_card.html` — Full-screen title with fade-in/fade-out
- `lower_third.html` — Speaker name + role (left side)
- `highlight_box.html` — Animated rectangle with text
- `transition_fade.html` — Smooth fade transition
- `transition_wipe.html` — Wipe effect
- `end_screen.html` — Subscribe/follow buttons

---

## Project Memory & Sessions

### Session Persistence
Editing decisions are saved in `videos/edit/project.md`:

```markdown
# My Video Project - May 2, 2026

## Decisions Made
- Removed filler words: umm (phrase 2), uh (phrase 5), false start (phrase 8)
- Applied grades: warm_cinematic to intro (0:00-0:30), neutral to body
- Added graphics: title card (0:00), lower third (0:30-end)

## Renders Completed
- render_1: First pass with filler removal ✓
- render_2: Added title card, recomposited ✓
- render_3: Self-eval caught subtitle timing, fixed ✓

## Final Output
- Duration: 8:42 (down from 12:15 original)
- Format: 1920x1080 H.264
- File: final.mp4 (250MB)
- Status: Ready to publish
```

**Multi-week projects:** Your decisions persist. Next session, just say:
```
"Continue editing my video. Load project.md and show me where we left off"
```

---

## Helper Functions

### Core Rendering
- `transcribe(video_path)` — Convert video to Scribe transcript
- `pack_transcripts(transcript_json)` — Create phrase-level markdown
- `timeline_view(start_sec, end_sec)` → PNG with filmstrip + waveform
- `render(edl_path)` → Render EDL to final.mp4
- `grade_segment(clip_path, preset_name)` → Apply color grading

### Batch Operations
- `transcribe_batch(directory)` — Transcribe all videos in folder (parallel)
- `render_graphics(html_path, duration_sec)` → HyperFrames rendering
- `batch_render(edl_list)` — Render multiple EDLs in parallel

### Utilities
- `validate_edl(edl_json)` → Check EDL for errors
- `preview_edl(edl_json)` → Show timeline preview before rendering
- `export_subtitles(edl_json, format)` → Export as SRT, VTT, or JSON

---

## Hard Production Rules

These are never bypassed (enforced by render.py):

1. **Word-Boundary Precision** — Every cut snaps to word start/end from transcript
2. **30ms Audio Fades** — All cut boundaries get 30ms fade-in/out (eliminates pops)
3. **No Mid-Word Cuts** — Prevents audio artifacts
4. **PTS Shifting for Overlays** — Graphics aligned frame-accurate to output timeline
5. **Subtitles Last** — Applied FINAL in filter chain to prevent overlay collision
6. **Lossless Concat** — `-c copy` for segment assembly (no quality loss)
7. **Self-Eval Loop** — Auto-verifies at every cut boundary
8. **Max 3 Render Passes** — Prevents infinite loops; stops with best attempt
9. **Per-Segment Grading** — Color corrections applied per segment, not globally
10. **Audio Event Tagging** — Laughter/applause/sighs marked for editorial decisions
11. **Speaker Diarization** — Automatic speaker identification (if multi-speaker)
12. **Session Memory** — All decisions persisted to project.md

---

## Workflow Examples

### Example 1: Quick Talking Head (15 min video)
```
User: "I recorded a 15-minute talk about AI. Here's the raw video."
       [uploads video to videos/raw/]

Claude: Transcribing...
        [runs transcribe → pack → timeline_view]
        
        Packed transcript loaded. I see:
        - 12 instances of "umm"
        - 8 false starts
        - 2 long pauses (>3 sec)
        - Consistent energy throughout
        
        Ready to edit. What would you like?

User: "Remove all filler words and pauses. Add subtitles. Apply warm grade.
       Add title card 'AI for Creators' at the start."

Claude: Generating EDL...
        - Marked all 12 "umm" for removal
        - Marked false starts and pauses
        - Set grades to "warm_cinematic"
        - Queued title card animation
        
        Rendering...
        [render → self-eval loop → 3 passes, all good]
        
        ✓ Done! Output: final.mp4 (8:42, down from 15:00)
        - Filler removed ✓
        - Subtitles burned in ✓
        - Title card animated ✓
        - Color graded ✓
```

### Example 2: Multi-Take Assembly
```
User: "I have 5 takes of my product demo script. Pick the best takes
       and assemble them."
       [uploads 5 clips]

Claude: Transcribing all 5 takes in parallel...
        [complete transcriptions in ~2 min]
        
        Analyzing delivery quality:
        - Take 1: Good energy, flubbed at 1:30
        - Take 2: Best overall, clean delivery
        - Take 3: Great intro (0:00-0:15), stumbles mid-script
        - Take 4: Consistent but slower pace
        - Take 5: Excellent energy, good pacing
        
        Recommendation:
        - Intro: Take 3 (0:00-0:15)
        - Main demo: Take 2 (full)
        - Outro: Take 5 (last 10 sec)

User: "Perfect, assemble those and remove filler."

Claude: Assembling and rendering...
        [render → output final.mp4]
        
        ✓ Done! Best-of-5 video assembled.
```

### Example 3: Tutorial with Graphics
```
User: "Tutorial walkthrough + voiceover. Add title cards for each step."
       [uploads video.mp4]

Claude: Packed transcript shows:
        "Step 1: Open the software" [0:05]
        "Step 2: Import your file" [1:20]
        "Step 3: Apply effects" [3:45]
        "Step 4: Export" [6:30]

User: "Add title cards: 'Step 1: Open', 'Step 2: Import', 'Step 3: Effects', 'Step 4: Export'
       Fade between each."

Claude: Rendering 4 title cards with fade animations...
        Compositing into main video...
        
        ✓ Done! Tutorial with animated step markers.
```

---

## Troubleshooting

### "API key invalid"
- Check `.env` file has `ELEVENLABS_API_KEY=sk_...` (get from https://elevenlabs.io/app/api-keys)
- Make sure it's a Scribe API key, not other key type

### "FFmpeg not found"
- Install: `brew install ffmpeg` (macOS) or `apt-get install ffmpeg` (Linux)
- Verify: `ffmpeg -version`

### "Video quality looks off"
- Check render settings in `.env`: `VIDEO_OUTPUT_QUALITY`, `VIDEO_OUTPUT_BITRATE`
- Run self-eval to catch color/audio issues: `"Self-eval this render"`

### "Subtitles overlapping graphics"
- This shouldn't happen (subtitles applied LAST by design)
- If it does: clear graphics and re-composite: `"Remove graphics and re-render subtitles only"`

### "Render taking forever"
- Large videos (4K, >1hr) take longer. Run HyperFrames in parallel for graphics.
- Check CPU usage: `top` or `Activity Monitor`

---

## What's Next?

- Record a talking head video
- Upload to `videos/raw/`
- Chat: `"Edit this. Remove filler, add title, apply warm grade"`
- Get polished final video in `videos/edit/final.mp4`

**Happy editing!** 🎬

