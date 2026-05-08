"""
Finish the edit:
  1. Create title_card.mp4 (4s, 1920x1080, dark bg + text via Pillow)
  2. Burn subtitles into body.mp4 via Pillow frame overlay → subtitled.mp4
  3. Concat title_card.mp4 + subtitled.mp4 → combined.mp4
  4. Loudnorm two-pass → final.mp4

Run from /Users/randyschutt/projects/video-studio:
  venv/bin/python burn_finish.py
"""

from __future__ import annotations
import json, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

EDIT   = Path("videos/edit")
BODY   = EDIT / "body.mp4"
SRT    = EDIT / "master.srt"
TITLE  = EDIT / "title_card.mp4"
SUBBED = EDIT / "subtitled.mp4"
COMBO  = EDIT / "combined.mp4"
FINAL  = EDIT / "final.mp4"

W, H, FPS = 1920, 1080, 30

# ── fonts ──────────────────────────────────────────────────────────────────
def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)

FONT_BOLD   = "/System/Library/Fonts/Helvetica.ttc"
FONT_LIGHT  = "/System/Library/Fonts/HelveticaNeue.ttc"

# ── helpers ────────────────────────────────────────────────────────────────
def run(cmd: list, **kw):
    print(f"  $ {' '.join(str(c) for c in cmd[:6])}{'…' if len(cmd)>6 else ''}")
    subprocess.run(cmd, check=True, **kw)


def srt_parse(path: Path) -> list[tuple[float, float, str]]:
    text = path.read_text()
    entries = []
    for block in text.strip().split("\n\n"):
        lines = [l.strip() for l in block.strip().splitlines()]
        if len(lines) < 3:
            continue
        ts_line = next((l for l in lines if "-->" in l), None)
        if not ts_line:
            continue
        def ts(s):
            h, m, rest = s.strip().split(":")
            sec, ms = rest.replace(",", ".").split(".")
            return int(h)*3600 + int(m)*60 + int(sec) + int(ms)/1000
        a, b = ts_line.split("-->")
        caption = " ".join(l for l in lines if "-->" not in l and not l.isdigit())
        entries.append((ts(a), ts(b), caption.strip()))
    return entries


# ── 1. Title card ──────────────────────────────────────────────────────────
def make_title_card():
    print("\n[1] Generating title card…")
    frames_dir = EDIT / "_title_frames"
    frames_dir.mkdir(exist_ok=True)

    total_frames = FPS * 4  # 4 seconds

    font_surah    = load_font(FONT_BOLD, 42)
    font_title    = load_font(FONT_BOLD, 84)
    font_subtitle = load_font(FONT_LIGHT, 30)

    surah_text = "Surah 39 – Az-Zumar"
    main_text  = "Worship Allah Alone"
    sub_text   = "The Groups (Az-Zumar) · Part 1"

    for f in range(total_frames):
        t = f / FPS
        # fade in 0-0.8s, hold, fade out last 0.8s
        if t < 0.8:
            alpha = t / 0.8
        elif t > 3.2:
            alpha = (4.0 - t) / 0.8
        else:
            alpha = 1.0
        alpha = max(0.0, min(1.0, alpha))

        img = Image.new("RGB", (W, H), (15, 15, 30))  # deep navy
        draw = ImageDraw.Draw(img)

        # accent line
        line_w = int(200 * alpha)
        lx = (W - line_w) // 2
        draw.rectangle([lx, H//2 - 130, lx + line_w, H//2 - 122],
                       fill=(201, 169, 110, int(255*alpha)))  # gold

        # surah label
        c_gold = (201, 169, 110, int(255*alpha))
        draw.text((W//2, H//2 - 95), surah_text,
                  font=font_surah, fill=tuple(int(x) for x in c_gold[:3]),
                  anchor="mm")

        # main title
        c_white = (255, 255, 255)
        draw.text((W//2, H//2 - 5), main_text,
                  font=font_title, fill=c_white, anchor="mm")

        # subtitle
        c_gray = (136, 136, 136)
        draw.text((W//2, H//2 + 70), sub_text,
                  font=font_subtitle, fill=c_gray, anchor="mm")

        # apply overall alpha blend with bg
        if alpha < 1.0:
            bg = Image.new("RGB", (W, H), (15, 15, 30))
            img = Image.blend(bg, img, alpha)

        img.save(frames_dir / f"f{f:04d}.png")

    run([
        "ffmpeg", "-y", "-framerate", str(FPS),
        "-i", str(frames_dir / "f%04d.png"),
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-an",  # no audio in title card
        str(TITLE)
    ])
    # cleanup frames
    for p in frames_dir.glob("*.png"):
        p.unlink()
    frames_dir.rmdir()
    print(f"  → {TITLE.name} done")


# ── 2. Burn subtitles ──────────────────────────────────────────────────────
def burn_subtitles():
    print("\n[2] Burning subtitles…")
    entries = srt_parse(SRT)

    # Get body duration/fps
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate,nb_frames",
         "-of", "default=noprint_wrappers=1", str(BODY)],
        capture_output=True, text=True, check=True
    )
    info = dict(l.split("=") for l in probe.stdout.strip().splitlines() if "=" in l)
    num, den = map(int, info["r_frame_rate"].split("/"))
    body_fps = num / den

    # Build subtitle overlay frames in a tmp dir
    font_sub = load_font(FONT_BOLD, 52)
    sub_h = 120  # height of subtitle strip

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        overlay_path = tmp / "subs_%06d.png"

        # We'll generate one PNG per second of unique subtitle state
        # to keep it fast — use ffmpeg overlay with concat_demux
        # Actually: generate a subtitle-only video (RGBA frames) and overlay

        # Build a mapping: frame_number → subtitle text (or None)
        # Get total frames from body
        dur_probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(BODY)],
            capture_output=True, text=True, check=True
        )
        body_dur = float(dur_probe.stdout.strip())
        total_frames = int(body_dur * body_fps) + 1

        print(f"  body: {body_dur:.1f}s @ {body_fps:.2f}fps → {total_frames} frames")
        print(f"  rendering {len(entries)} subtitle cues…")

        # Build frame→text index (only transition points to save memory)
        # Generate PNG for each unique subtitle window
        seen = {}
        frame_texts: dict[int, str | None] = {}
        for start_s, end_s, text in entries:
            fs = max(0, int(start_s * body_fps))
            fe = min(total_frames, int(end_s * body_fps) + 1)
            for f in range(fs, fe):
                frame_texts[f] = text

        # Generate subtitle overlay PNG frames (transparent background)
        # Use a script that writes frames via ffmpeg stdin to avoid disk I/O
        # Strategy: write one PNG per unique text change, use concat demuxer

        events: list[tuple[float, float, str | None]] = []
        # Convert frame_texts to time-ranges
        prev_text = None
        start_f = 0
        for f in range(total_frames + 1):
            text = frame_texts.get(f)
            if text != prev_text:
                if prev_text is not None or f > 0:
                    events.append((start_f / body_fps, f / body_fps, prev_text))
                prev_text = text
                start_f = f
        if prev_text is not None:
            events.append((start_f / body_fps, total_frames / body_fps, prev_text))

        # Write PNG for each unique text and build concat list
        concat_lines = []
        img_dir = tmp / "imgs"
        img_dir.mkdir()

        unique_texts: dict[str | None, Path] = {}
        for idx, (ts, te, text) in enumerate(events):
            dur = te - ts
            if dur <= 0:
                continue
            if text not in unique_texts:
                img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                if text:
                    draw = ImageDraw.Draw(img)
                    # Shadow
                    draw.text((W//2 + 2, H - 130 + 2), text,
                              font=font_sub, fill=(0, 0, 0, 200), anchor="mm")
                    # White text
                    draw.text((W//2, H - 130), text,
                              font=font_sub, fill=(255, 255, 255, 255), anchor="mm")
                p = img_dir / f"sub_{idx:05d}.png"
                img.save(p)
                unique_texts[text] = p
            else:
                p = unique_texts[text]

            concat_lines.append(f"file '{p}'\nduration {dur:.6f}")

        concat_file = tmp / "subs_concat.txt"
        concat_file.write_text("\n".join(concat_lines))

        # Encode subtitle overlay video
        sub_overlay = tmp / "sub_overlay.mp4"
        run([
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-vf", f"scale={W}:{H},format=yuva420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18",
            "-pix_fmt", "yuva420p",
            "-movflags", "+faststart",
            str(sub_overlay)
        ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

        # Overlay subtitle video on body
        run([
            "ffmpeg", "-y",
            "-i", str(BODY),
            "-i", str(sub_overlay),
            "-filter_complex", "[0:v][1:v]overlay=0:0[outv]",
            "-map", "[outv]", "-map", "0:a",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-c:a", "copy",
            "-movflags", "+faststart",
            str(SUBBED)
        ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    print(f"  → {SUBBED.name} done")


# ── 3. Concat title + body ─────────────────────────────────────────────────
def concat_title_body():
    print("\n[3] Prepending title card…")
    # Add silent audio to title card so concat works
    title_with_audio = EDIT / "title_card_audio.mp4"
    dur_probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(TITLE)],
        capture_output=True, text=True, check=True
    )
    title_dur = float(dur_probe.stdout.strip())
    run([
        "ffmpeg", "-y",
        "-i", str(TITLE),
        "-f", "lavfi", "-i", f"anullsrc=channel_layout=stereo:sample_rate=48000",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-t", str(title_dur),
        "-movflags", "+faststart",
        str(title_with_audio)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    concat_txt = EDIT / "_concat_final.txt"
    concat_txt.write_text(
        f"file '{title_with_audio.resolve()}'\nfile '{SUBBED.resolve()}'\n"
    )
    run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart",
        str(COMBO)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    concat_txt.unlink(missing_ok=True)
    title_with_audio.unlink(missing_ok=True)
    print(f"  → {COMBO.name} done")


# ── 4. Loudnorm two-pass ───────────────────────────────────────────────────
def loudnorm():
    print("\n[4] Loudness normalization (-14 LUFS)…")
    filter_str = "loudnorm=I=-14:TP=-1:LRA=11:print_format=json"
    proc = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-nostats", "-i", str(COMBO),
         "-af", filter_str, "-vn", "-f", "null", "-"],
        capture_output=True, text=True
    )
    stderr = proc.stderr
    s, e = stderr.rfind("{"), stderr.rfind("}")
    meas = json.loads(stderr[s:e+1]) if s != -1 and e > s else None

    if meas:
        print(f"  measured: {meas['input_i']} LUFS  TP={meas['input_tp']}")
        af = (f"loudnorm=I=-14:TP=-1:LRA=11"
              f":measured_I={meas['input_i']}:measured_TP={meas['input_tp']}"
              f":measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}"
              f":offset={meas['target_offset']}:linear=true")
    else:
        print("  measurement failed, using 1-pass")
        af = "loudnorm=I=-14:TP=-1:LRA=11"

    run([
        "ffmpeg", "-y", "-i", str(COMBO),
        "-c:v", "copy", "-af", af,
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", str(FINAL)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    size = FINAL.stat().st_size / 1024 / 1024
    print(f"\n✓ Done! → {FINAL}  ({size:.1f} MB)")


if __name__ == "__main__":
    import os
    os.chdir("/Users/randyschutt/projects/video-studio")
    make_title_card()
    burn_subtitles()
    concat_title_body()
    loudnorm()
