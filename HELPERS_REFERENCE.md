# Video Studio Helpers Reference

Low-level Python functions available in the editing pipeline. These are called by the main SKILL.md workflow.

## Core Helpers (video-use/helpers/)

### transcribe.py
Converts raw video to ElevenLabs Scribe transcript with word-level timestamps.

```python
from helpers.transcribe import transcribe

# Basic usage
transcripts = transcribe("videos/raw/my_video.mp4")
# Returns: Scribe JSON with speaker diarization, word timings, audio events

# Transcripts are cached:
# videos/edit/transcripts/my_video.json
```

**Output structure:**
```json
{
  "utterances": [
    {
      "text": "So today we're going to talk about",
      "speaker": "speaker_0",
      "words": [
        {
          "word": "So",
          "start": 2.1,
          "end": 2.3,
          "confidence": 0.98
        },
        ...
      ],
      "audio_events": [
        {
          "event": "sigh",
          "timestamp": 5.5
        }
      ]
    }
  ]
}
```

---

### pack_transcripts.py
Converts raw Scribe JSON into phrase-level markdown for LLM reasoning.

```python
from helpers.pack_transcripts import pack_transcripts

packed = pack_transcripts(
    transcript_path="videos/edit/transcripts/my_video.json",
    output_path="videos/edit/takes_packed.md"
)
# Outputs: takes_packed.md with phrase-level breakdown
```

**Output format (takes_packed.md):**
```markdown
## Speaker 1 (speaker_0)

**Phrase 1** [0:02→0:05] "So today we're going to talk about"
**Phrase 2** [0:05→0:11] "umm, building a video editing pipeline" ← [FILLER]
**Phrase 3** [0:11→0:16] "using open source tools"
**Silence** [0:16→0:22] (6 sec gap)

**Phrase 4** [0:22→0:28] "First, you record your video"
```

**Grouping rules:**
- Breaks on silence ≥0.5s
- Breaks on speaker change
- Otherwise: continuous phrase
- Marks: fillers, audio events, speaker labels

---

### render.py
Core rendering engine. Converts Edit Decision List (EDL) to final video.

```python
from helpers.render import render

result = render(
    edl_path="videos/edit/edl.json",
    output_path="videos/edit/final.mp4",
    quality="1080p",
    bitrate="8000k"
)
# Returns: render_result with status, duration, issues
```

**EDL input structure:**
```json
{
  "source": "videos/raw/my_video.mp4",
  "segments": [
    {
      "id": "seg1",
      "start_phrase": 1,
      "end_phrase": 3,
      "exclude_ranges": [[5, 11]],
      "grade": "warm_cinematic",
      "duration": 11
    }
  ],
  "overlays": [
    {
      "type": "title_card",
      "path": "videos/edit/animations/title_1.mp4",
      "start": 0,
      "duration": 3
    }
  ],
  "subtitles": {
    "enabled": true,
    "style": "2-word-uppercase"
  }
}
```

**What render() does:**
1. Parses EDL and source video
2. Extracts segments with word-boundary precision
3. Applies 30ms audio fades (eliminates pops)
4. Applies per-segment color grades
5. Overlays graphics with PTS shifting
6. Burns subtitles (LAST step)
7. Encodes to H.264
8. Self-evaluates output
9. Returns result with any issues detected

---

### grade.py
Color grading engine. Applies presets or custom FFmpeg filters.

```python
from helpers.grade import grade_segment

# Using preset
graded = grade_segment(
    clip_path="videos/edit/seg1.mp4",
    preset="warm_cinematic"
)

# Or custom ffmpeg filter
graded = grade_segment(
    clip_path="videos/edit/seg1.mp4",
    filter_string="eq=brightness=0.1:contrast=1.2"
)
```

**Available presets:**
- `none` — No grading
- `subtle` — Mild color adjustment
- `neutral` — Clean, bright look
- `neutral_punch` — Punch up saturation & contrast
- `warm_cinematic` — Golden tones, warmth, filmlike
- `cool_professional` — Blue tones, professional feel
- `high_contrast` — Dramatic contrast boost

---

### timeline_view.py
Generates visual preview of audio/video (filmstrip + waveform).

```python
from helpers.timeline_view import timeline_view

png = timeline_view(
    video_path="videos/raw/my_video.mp4",
    start_sec=0,
    end_sec=30,
    output_path="videos/edit/timeline_preview.png"
)
```

**Output:** PNG with:
- Filmstrip (video frames)
- Waveform (audio amplitude)
- Word labels
- Silence gaps highlighted
- Timeline ruler

Used for visual decision-making (don't process every frame, only when needed).

---

### transcribe_batch.py
Parallel transcription of multiple videos.

```python
from helpers.transcribe_batch import transcribe_batch

results = transcribe_batch(
    video_dir="videos/raw/",
    workers=4
)
# Transcribes all .mp4 files in parallel
# Returns: {filename: transcript}
```

---

## Batch Processing

### render_edl_batch
Render multiple EDLs in parallel.

```python
from helpers.render import render_edl_batch

results = render_edl_batch([
    "videos/edit/edl_1.json",
    "videos/edit/edl_2.json",
    "videos/edit/edl_3.json"
])
```

---

## FFmpeg Integration

The render pipeline uses FFmpeg filters:

```bash
# Extract segment with word-boundary cuts
ffmpeg -i input.mp4 -ss 2.1 -to 11.3 -c copy segment.mp4

# Apply color grade
ffmpeg -i segment.mp4 -vf "eq=brightness=0.1:contrast=1.2:saturation=1.3" graded.mp4

# Apply audio fade
ffmpeg -i segment.mp4 -af "afade=t=in:st=0:d=0.03,afade=t=out:st=11.27:d=0.03" faded.mp4

# Overlay graphic
ffmpeg -i main.mp4 -i overlay.mp4 -filter_complex "[0][1]overlay=0:0" composited.mp4

# Burn subtitles
ffmpeg -i video.mp4 -vf "subtitles=subtitles.srt" final.mp4

# Concat segments
ffmpeg -f concat -safe 0 -i segments.txt -c copy output.mp4
```

---

## ElevenLabs Scribe API

Requires `ELEVENLABS_API_KEY` in `.env`:

```python
import requests
import os

api_key = os.getenv("ELEVENLABS_API_KEY")

# Upload audio
response = requests.post(
    "https://api.elevenlabs.io/v1/scribe/transcribe",
    headers={"xi-api-key": api_key},
    files={"file": open("audio.wav", "rb")}
)

transcript = response.json()
# Returns: word-level timestamps, speaker diarization, audio events
```

**Cost:** ~$0.30/hour transcribed

---

## Workflow Integration

Typical calling sequence:

```python
# 1. Transcribe
transcripts = transcribe("videos/raw/my_video.mp4")

# 2. Pack
packed = pack_transcripts(transcripts)

# 3. Generate EDL (via LLM/human decision)
edl = {
    "source": "videos/raw/my_video.mp4",
    "segments": [
        {"start_phrase": 1, "end_phrase": 5, "grade": "warm_cinematic"},
        {"start_phrase": 6, "end_phrase": 10, "exclude_ranges": [[5, 11]]}
    ],
    "subtitles": {"enabled": True}
}

# 4. Render
result = render("videos/edit/edl.json", "videos/edit/final.mp4")

# 5. Self-eval (automatic in render.py)
if result["issues"]:
    print(f"Issues found: {result['issues']}")
    # Re-render or request human fix
else:
    print(f"✓ Final video: {result['output_path']}")
```

---

## Performance Tips

- **Transcribe once, cache forever** — Videos are cached in `videos/edit/transcripts/`
- **Parallel batch operations** — Use `transcribe_batch` for multiple videos
- **Pack once, reuse** — `takes_packed.md` used for all editing iterations
- **Render incrementally** — Edit and render small sections before full video
- **Use presets** — Pre-built color grades faster than custom filters

---

## Troubleshooting

### "TranscriptionError: API key invalid"
- Check `.env`: `ELEVENLABS_API_KEY=sk_...`
- Get key from https://elevenlabs.io/app/api-keys

### "RenderError: FFmpeg not found"
- Install: `brew install ffmpeg` or `apt-get install ffmpeg`

### "FileNotFoundError: videos/raw/my_video.mp4"
- Verify file path
- Place video in `videos/raw/`

### "Out of memory during render"
- Render shorter clips individually
- Check available disk space
- Reduce `FFMPEG_THREADS` in `.env`

---

## Advanced Usage

### Custom Color Grading
Instead of preset, pass custom FFmpeg filter:

```python
custom_filter = (
    "eq=brightness=0.15:contrast=1.15:saturation=1.25:"
    "hue=5|colorbalance=rs=0.05:gs=0:bs=-0.05"
)

grade_segment(clip, filter_string=custom_filter)
```

### Custom Audio Processing
```python
custom_audio_filter = (
    "aecho=0.8:0.9:100:0.3|"  # Echo effect
    "afade=t=in:st=0:d=0.03"   # Fade in
)

# Applied in render.py via FFmpeg
```

### Extracting Segments Only (No Rendering)
```python
# If you just want the segment files without full rendering:
from helpers.render import extract_segments

segments = extract_segments(
    video_path="videos/raw/my_video.mp4",
    segment_list=[(0, 5), (10, 15), (20, 30)]
)
```

---

For workflow examples, see [SKILL.md](./SKILL.md).
For installation, see [SETUP.md](./SETUP.md).

