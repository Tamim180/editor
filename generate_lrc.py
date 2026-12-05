#!/usr/bin/env python3
"""Create Enhanced LRC word timings with CPU WhisperX and optional Demucs."""

from __future__ import annotations

import argparse
import gc
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def require_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg was not found. Install it with: sudo pacman -S ffmpeg")


def demucs_vocals(source: Path, work_dir: Path) -> Path:
    """Separate vocals in a subprocess so its model memory is released on exit."""
    cmd = [sys.executable, "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs",
           "-d", "cpu", "-o", str(work_dir), str(source)]
    subprocess.run(cmd, check=True)
    vocal = work_dir / "htdemucs" / source.stem / "vocals.wav"
    if not vocal.is_file():
        raise RuntimeError(f"Demucs completed but vocals file was not found: {vocal}")
    return vocal


def read_lyrics(path: Path) -> tuple[str, list[int]]:
    lines = [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if not lines:
        raise ValueError("Lyrics file has no non-empty lines")
    counts = [len(re.findall(r"\S+", line)) for line in lines]
    return " ".join(lines), counts


def recover_word_times(segments: list[dict[str, Any]], duration: float) -> list[dict[str, Any]]:
    words: list[dict[str, Any]] = []
    for segment in segments:
        for item in segment.get("words", []) or []:
            text = str(item.get("word", "")).strip()
            if text:
                words.append({"word": text, "start": item.get("start"), "end": item.get("end"),
                              "score": item.get("score")})
    if not words:
        raise RuntimeError("Alignment produced no words. Check the language and audio quality.")

    # Fill absent or invalid timestamps using the surrounding known timings.
    known = [i for i, w in enumerate(words) if isinstance(w["start"], (int, float)) and
             isinstance(w["end"], (int, float)) and w["end"] >= w["start"]]
    if not known:
        # Evenly distribute as a last-resort fallback rather than emitting invalid LRC.
        step = max(duration, 0.01) / len(words)
        for i, w in enumerate(words):
            w["start"], w["end"] = i * step, (i + 1) * step
        return words
    for i, w in enumerate(words):
        if i in known:
            continue
        before = max((j for j in known if j < i), default=None)
        after = min((j for j in known if j > i), default=None)
        if before is None:
            start = max(0.0, float(words[after]["start"]) - 0.08 * (after - i))  # type: ignore[index]
        else:
            start = float(words[before]["end"])
        if after is None:
            end = min(duration, start + 0.16)
        else:
            next_start = float(words[after]["start"])
            gap = max(0.0, next_start - start)
            if before is None:
                start += gap * (1 / (after - i + 1))
            end = start + gap / (after - i + 1)
        w["start"], w["end"] = start, max(start, end)
    return words


def timestamp(seconds: float) -> str:
    centiseconds = max(0, round(seconds * 100))
    minutes, rem = divmod(centiseconds, 6000)
    secs, cs = divmod(rem, 100)
    return f"{minutes:02d}:{secs:02d}.{cs:02d}"


def enhanced_lrc(words: list[dict[str, Any]], line_counts: list[int] | None = None) -> str:
    if not line_counts:
        # Whisper segments represent phrase/line boundaries.
        out: list[str] = []
        grouped: list[tuple[float, list[dict[str, Any]]]] = []
        for word in words:
            # Word list may carry an internal segment marker, otherwise make each phrase a line.
            key = word.get("_segment", 0)
            if not grouped or grouped[-1][0] != key:
                grouped.append((key, []))
            grouped[-1][1].append(word)
        for _, group in grouped:
            if group:
                out.append(f"[{timestamp(float(group[0]['start']))}] " + " ".join(
                    f"<{timestamp(float(w['start']))}> {w['word']}" for w in group))
        return "\n".join(out) + "\n"
    out = []
    cursor = 0
    for count in line_counts:
        group = words[cursor:cursor + count]
        cursor += count
        if group:
            out.append(f"[{timestamp(float(group[0]['start']))}] " + " ".join(
                f"<{timestamp(float(w['start']))}> {w['word']}" for w in group))
    if cursor < len(words):
        group = words[cursor:]
        out.append(f"[{timestamp(float(group[0]['start']))}] " + " ".join(
            f"<{timestamp(float(w['start']))}> {w['word']}" for w in group))
    return "\n".join(out) + "\n"


def generate_lrc_file(
    source: Path,
    output_dir: Path,
    model: str = "small",
    language: str | None = None,
    no_vocals: bool = False,
    lyrics_file: Path | None = None,
    save_json: bool = False,
) -> Path:
    """
    Core pipeline, importable so other code (e.g. fetcher.py's local-generation
    fallback) can call this directly instead of shelling out to the CLI.
    Returns the Path of the .lrc file it wrote. Raises RuntimeError /
    OSError / ValueError / ImportError / subprocess.CalledProcessError on
    failure - callers should catch those, same as the CLI does.
    """
    source = Path(source).expanduser().resolve()
    if not source.is_file():
        raise ValueError(f"input file does not exist: {source}")
    if source.suffix.lower() not in {".mp3", ".m4a"}:
        raise ValueError("input audio must have an .mp3 or .m4a extension")
    if lyrics_file and not Path(lyrics_file).is_file():
        raise ValueError(f"lyrics file does not exist: {lyrics_file}")

    require_ffmpeg()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="lrcvid-") as temporary:
        temp = Path(temporary)
        audio = source
        if not no_vocals:
            print("Separating vocals with Demucs (CPU)...", flush=True)
            audio = demucs_vocals(source, temp)
            gc.collect()

        import soundfile as sf
        import whisperx

        info = sf.info(str(audio))
        duration = float(info.duration)
        print(f"Loading WhisperX {model} on CPU (int8)...", flush=True)
        wx_model = whisperx.load_model(model, "cpu", compute_type="int8", language=language)
        if lyrics_file:
            transcript, lyric_counts = read_lyrics(Path(lyrics_file))
            segments = [{"start": 0.0, "end": duration, "text": transcript}]
            detected_language = language or "en"
        else:
            result = wx_model.transcribe(str(audio), language=language, batch_size=1)
            segments = result["segments"]
            detected_language = result.get("language", language or "en")
            lyric_counts = None
        del wx_model
        gc.collect()

        align_model, metadata = whisperx.load_align_model(language_code=detected_language, device="cpu")
        aligned = whisperx.align(segments, align_model, metadata, str(audio), "cpu", return_char_alignments=False)
        del align_model, metadata
        gc.collect()

        words: list[dict[str, Any]] = []
        for segment_index, segment in enumerate(aligned.get("segments", [])):
            for item in segment.get("words", []) or []:
                text = str(item.get("word", "")).strip()
                if text:
                    words.append({"word": text, "start": item.get("start"), "end": item.get("end"),
                                  "score": item.get("score"), "_segment": segment_index})
        if not words:
            raise RuntimeError("Alignment produced no words. Check the language and audio quality.")
        words = recover_word_times(aligned.get("segments", []), duration)
        if not lyric_counts:
            # recover_word_times doesn't retain segment indices; rebuild by order
            # so phrase-level LRC lines still match WhisperX's own line breaks.
            k = 0
            for segment_index, seg in enumerate(aligned.get("segments", [])):
                for item in seg.get("words", []) or []:
                    if str(item.get("word", "")).strip() and k < len(words):
                        words[k]["_segment"] = segment_index
                        k += 1

        stem = source.stem
        lrc_path = output_dir / f"{stem}.lrc"
        lrc_path.write_text(enhanced_lrc(words, lyric_counts), encoding="utf-8")
        if save_json:
            clean_words = [{k: v for k, v in word.items() if k != "_segment"} for word in words]
            (output_dir / f"{stem}.json").write_text(json.dumps({"audio": source.name,
                "language": detected_language, "model": model, "words": clean_words},
                ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return lrc_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_audio", type=Path, help="Input audio file (.mp3 or .m4a)")
    parser.add_argument("-o", "--output-dir", type=Path, default=Path("./output"))
    parser.add_argument("-m", "--model", choices=("tiny", "base", "small", "medium"), default="small")
    parser.add_argument("-l", "--language", help="Language code, for example en or bn")
    parser.add_argument("--no-vocals", action="store_true", help="Skip Demucs vocal separation")
    parser.add_argument("--lyrics-file", type=Path, help="Ground-truth lyrics; skip ASR and align these words")
    parser.add_argument("--save-json", action="store_true", help="Also save aligned word timings as JSON")
    args = parser.parse_args()
    try:
        lrc_path = generate_lrc_file(
            args.input_audio, args.output_dir, model=args.model, language=args.language,
            no_vocals=args.no_vocals, lyrics_file=args.lyrics_file, save_json=args.save_json,
        )
        print(f"Wrote {lrc_path}")
        return 0
    except (RuntimeError, subprocess.CalledProcessError, OSError, ValueError, ImportError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
