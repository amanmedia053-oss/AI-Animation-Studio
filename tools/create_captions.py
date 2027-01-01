#!/usr/bin/env python3
"""Create elegant multilingual timed subtitles (ASS) from narration audio."""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
from pathlib import Path

from faster_whisper import WhisperModel


def ass_time(seconds: float) -> str:
    total = max(0, round(seconds * 100))
    hours, rem = divmod(total, 360000)
    minutes, rem = divmod(rem, 6000)
    secs, centis = divmod(rem, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"


def chunks(words, max_words=7):
    current = []
    for word in words:
        current.append(word)
        if len(current) >= max_words or re.search(r"[.!?؟،؛,:]$", word):
            yield current
            current = []
    if current:
        yield current


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--audio", required=True, help="Narration/audio file")
    p.add_argument("--output", default="output/captions.ass")
    p.add_argument("--language", default="auto", help="auto, ps, fa, en, or another Whisper language code")
    p.add_argument("--model", default="small", choices=["tiny", "base", "small", "medium"])
    p.add_argument("--font", default="Noto Sans Arabic")
    p.add_argument("--font-size", type=int, default=54)
    p.add_argument("--burn-video", default="", help="Optional MP4 to burn subtitles into")
    args = p.parse_args()

    audio = Path(args.audio).resolve()
    if not audio.is_file():
        raise SystemExit(f"Audio file not found: {audio}")
    out = Path(args.output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    language = None if args.language == "auto" else args.language
    segments, info = model.transcribe(str(audio), language=language, beam_size=5, word_timestamps=True, vad_filter=True)

    rows = []
    for segment in segments:
        words = [w.word.strip() for w in (segment.words or []) if w.word.strip()]
        if not words:
            text = segment.text.strip()
            if text:
                rows.append((segment.start, segment.end, text))
            continue
        # Keep captions readable: short phrases, not full paragraphs.
        for group in chunks(words, 7):
            phrase = " ".join(group).strip()
            if phrase:
                rows.append((group[0].start, group[-1].end, phrase))

    if not rows:
        raise SystemExit("Speech recognition returned no caption text.")

    header = f"""[Script Info]
Title: AI Animation Studio Captions
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
PlayResX: 1920
PlayResY: 1080
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Elegant,{args.font},{args.font_size},&H00FFFFFF,&H0000D7FF,&HCC101820,&H99081018,1,0,0,0,100,100,0,0,3,2.6,1.2,2,110,110,92,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for start, end, text in rows:
        safe = text.replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}")
        events.append(f"Dialogue: 0,{ass_time(start)},{ass_time(max(end, start + 0.35))},Elegant,,0,0,0,,{safe}")
    out.write_text(header + "\n".join(events) + "\n", encoding="utf-8")

    print(f"CAPTIONS_OK language={info.language} segments={len(rows)} file={out}")
    if args.burn_video:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise SystemExit("FFmpeg is required to burn captions into video.")
        video = Path(args.burn_video).resolve()
        if not video.is_file():
            raise SystemExit(f"Video not found: {video}")
        target = video.with_name(video.stem + "_captioned.mp4")
        # ASS subtitles are rendered by libass; Noto fonts provide Arabic/Pashto glyph coverage.
        subprocess.run([ffmpeg, "-y", "-i", str(video), "-vf", f"ass={out}", "-c:v", "libx264",
                        "-preset", "medium", "-crf", "19", "-c:a", "copy", str(target)], check=True)
        print(f"CAPTIONED_VIDEO_OK {target}")


if __name__ == "__main__":
    main()
