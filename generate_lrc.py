#!/usr/bin/env python3
"""Create Enhanced LRC word timings with CPU WhisperX and optional Demucs.

Importable: generate_lrc_file(audio, output_dir, ...) -> Path of the .lrc
(used by lrcvid's fetcher.py). Also works as a CLI.

Each word is written as  <start> word <end>  so lrcvid knows how long every
word is held (needed for the shake/grow/shatter effects on long notes).
"""

from __future__ import annotations

import argparse
from difflib import SequenceMatcher
import gc
import json
import os
import re
import selectors
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import Any

from romanize import alignment_language, romanize_lrc, romanize_text
from operation_control import OperationCancelled


# WhisperX has no built-in Bengali aligner.
ALIGNMENT_MODELS = {
    "bn": "arijitx/wav2vec2-xls-r-300m-bengali",
}

ECHORA_MODEL = "hcxlabs/echora-kara-300m"


def _echora_command() -> str | None:
    configured = os.environ.get("LRCVID_ECHORA_KARA_ALIGNER")
    if configured:
        return configured if os.path.isfile(configured) else shutil.which(configured)
    local = Path(__file__).resolve().parent / ".venv-echora" / "bin" / "echora-kara-align"
    return str(local) if local.is_file() else shutil.which("echora-kara-align")


def _align_with_echora(audio_path: Path, lyrics_path: Path, output_path: Path,
                       duration: float, progress_callback=None) -> bool:
    """Use the optional lyric-trained aligner for Bengali; return False if it is not installed."""
    command = _echora_command()
    if not command:
        return False

    source_lines = [line.strip() for line in lyrics_path.read_text(encoding="utf-8-sig").splitlines()
                    if line.strip()]
    if not source_lines:
        raise ValueError("Lyrics file has no non-empty lines")
    workspace = Path(tempfile.mkdtemp(prefix="lrcvid_echora_"))
    try:
        input_text = workspace / "lyrics.txt"
        input_text.write_text("\n".join(source_lines) + "\n", encoding="utf-8")
        default_model_dir = Path(__file__).resolve().parent / "models" / "echora-kara-300m"
        model_setting = os.environ.get(
            "LRCVID_ECHORA_MODEL", str(default_model_dir) if default_model_dir.is_dir() else ECHORA_MODEL)
        local_model = Path(model_setting).expanduser()
        if not local_model.is_absolute():
            local_model = Path(__file__).resolve().parent / local_model
        model = str(local_model) if local_model.is_dir() else model_setting
        cmd = [
            command, "--path_io", str(workspace), "--input_audio", str(audio_path),
            "--input_text", str(input_text), "--model", "yohane", "--hf_model_path", model,
            "--lang", "bn", "--label_rules", "v3-sung", "--head_correct", "0",
            "--tail_correct", "0", "--offset", "0", "--bpm", "0", "--no-gpu",
            "--min_token_ms", "100", "--min_letter_ms", "40", "--duration_pace_ratio", "0.9",
            "--vocal_activity_weight", "2.0", "--exact_frame_clock", "--blank_free_tokens",
            "--background_decoding",
        ]
        env = os.environ.copy()
        env.setdefault("ECHORA_KARA_TEXT_BONUS", "0.4")
        env.setdefault("ECHORA_KARA_IN_LINE_GAP_COST", "0.2")
        echora_root = Path(__file__).resolve().parent / ".tools" / "echora-kara"
        lid_model = echora_root / "resources" / "lid.176.ftz"
        if lid_model.is_file():
            env.setdefault("ECHORA_KARA_LID_MODEL", str(lid_model))
        if progress_callback:
            progress_callback("Aligning Bengali lyrics with Echora Kara (song-trained model)", -1)

        proc = subprocess.Popen(cmd, cwd=str(echora_root) if echora_root.is_dir() else None,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace", env=env)
        try:
            while True:
                try:
                    stdout, _ = proc.communicate(timeout=2)
                    break
                except subprocess.TimeoutExpired:
                    if progress_callback:
                        progress_callback("Aligning Bengali lyrics with Echora Kara (song-trained model)", -1)
        except BaseException:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            raise
        if proc.returncode:
            details = (stdout or "").strip()[-5000:]
            raise RuntimeError(f"Echora Kara alignment failed (exit {proc.returncode}).\n{details}")

        alignment_path = workspace / "o.alignment.json"
        if not alignment_path.is_file():
            raise RuntimeError("Echora Kara completed without writing o.alignment.json")
        document = json.loads(alignment_path.read_text(encoding="utf-8"))
        aligned_lines = document.get("alignment", {}).get("lines", [])
        by_index = {line.get("source_index", i): line for i, line in enumerate(aligned_lines)}
        word_groups: list[list[dict[str, Any]]] = []
        line_counts: list[int] = []
        for line_index, line in enumerate(source_lines):
            words = re.findall(r"\S+", line)
            line_counts.append(len(words))
            times: list[list[float]] = [[] for _ in words]
            # The model's Indic normalizer keeps each source word in token text; this
            # maps subword tokens too, by matching their source spelling in order.
            compact_chars: list[str] = []
            char_to_word: list[int] = []
            for word_index, word in enumerate(words):
                compact_word = unicodedata.normalize("NFC", word).casefold()
                compact_chars.extend(compact_word)
                char_to_word.extend([word_index] * len(compact_word))
            compact_source = "".join(compact_chars)
            cursor = 0
            tokens = by_index.get(line_index, {}).get("tokens", [])
            for token_index, token in enumerate(tokens):
                surface = "".join(unicodedata.normalize("NFC", str(token.get("text", ""))).casefold().split())
                if not surface or not words:
                    continue
                position = compact_source.find(surface, cursor)
                if position >= 0:
                    cursor = position + len(surface)
                    owners = set(char_to_word[position:cursor])
                else:
                    # Punctuation/normalizer edge cases still get a nearby word time.
                    owners = {min(len(words) - 1, token_index * len(words) // max(len(tokens), 1))}
                start = float(token.get("start_ms", 0)) / 1000.0
                end = float(token.get("end_ms", token.get("start_ms", 0))) / 1000.0
                for owner in owners:
                    times[owner].extend((start, max(start, end)))
            word_groups.append([
                {"word": word, "start": min(t[::2]) if t else None,
                 "end": max(t[1::2]) if t else None}
                for word, t in zip(words, times)
            ])

        flat_words = [word for group in word_groups for word in group]
        known = [i for i, word in enumerate(flat_words) if word["start"] is not None]
        if not known:
            raise RuntimeError("Echora Kara returned no lyric word timings")
        cursor = 0
        while cursor < len(flat_words):
            if flat_words[cursor]["start"] is not None:
                cursor += 1
                continue
            first = cursor
            while cursor < len(flat_words) and flat_words[cursor]["start"] is None:
                cursor += 1
            count = cursor - first
            left = float(flat_words[first - 1]["end"]) if first else 0.0
            right = float(flat_words[cursor]["start"]) if cursor < len(flat_words) else max(duration, left)
            if right < left:
                right = left
            step = (right - left) / count
            for offset in range(count):
                flat_words[first + offset]["start"] = left + offset * step
                flat_words[first + offset]["end"] = left + (offset + 1) * step

        output_path.write_text(romanize_lrc(enhanced_lrc(flat_words, line_counts)), encoding="utf-8")
        if progress_callback:
            progress_callback("Echora Kara lyric alignment complete", 100)
        return True
    finally:
        shutil.rmtree(workspace, ignore_errors=True)


def require_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg was not found. Install it with: sudo pacman -S ffmpeg")


def _probe_duration(audio: Path) -> float:
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(audio)],
            capture_output=True, text=True, check=True)
        return max(0.0, float(result.stdout.strip()))
    except (OSError, subprocess.SubprocessError, ValueError):
        return 0.0


def demucs_vocals(source: Path, work_dir: Path, progress_callback=None) -> Path:
    """Separate vocals in a subprocess so its model memory is released on exit."""
    cmd = [sys.executable, "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs",
           "-d", "cpu", "-o", str(work_dir), str(source)]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    output = bytearray()
    buffer = ""
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(proc.stderr, selectors.EVENT_READ)
            while selector.get_map():
                for key, _ in selector.select(timeout=0.2):
                    chunk = os.read(key.fd, 4096)
                    if not chunk:
                        selector.unregister(key.fileobj)
                        continue
                    output.extend(chunk)
                    buffer += chunk.decode("utf-8", errors="replace")
                    matches = re.findall(r"\b(\d{1,3})%\|", buffer)
                    if matches and progress_callback:
                        progress_callback("Separating vocals with Demucs", int(matches[-1]))
                    # Keep partial progress text in case a percent token straddles chunks.
                    buffer = buffer[-256:]
    except BaseException:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        raise
    return_code = proc.wait()
    if return_code:
        raise subprocess.CalledProcessError(return_code, cmd, stderr=bytes(output).decode("utf-8", errors="replace"))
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
            end = start + gap / (after - i + 1)
            start += gap * (1 / (after - i + 1)) if before is None else 0.0
        w["start"], w["end"] = start, max(start, end)
    return words


def complete_expected_word_times(segments: list[dict[str, Any]], expected_words: list[str],
                                 duration: float, begin: float = 0.0) -> list[dict[str, Any]]:
    """Return one timed record per source lyric word, including unaligned words."""
    aligned: list[dict[str, Any]] = []
    for segment in segments:
        for item in segment.get("words", []) or []:
            word = str(item.get("word", "")).strip()
            if word:
                aligned.append({"word": word, "start": item.get("start"),
                                "end": item.get("end"), "score": item.get("score")})

    def normalize(word: str) -> str:
        return re.sub(r"[^\w]", "", word, flags=re.UNICODE).casefold()

    expected_keys = [normalize(word) for word in expected_words]
    aligned_keys = [normalize(item["word"]) for item in aligned]
    slots: list[dict[str, Any] | None] = [None] * len(expected_words)
    matcher = SequenceMatcher(a=expected_keys, b=aligned_keys, autojunk=False)
    for tag, a0, a1, b0, b1 in matcher.get_opcodes():
        if tag == "equal":
            for offset in range(a1 - a0):
                slots[a0 + offset] = aligned[b0 + offset]
        elif tag == "replace" and a1 > a0 and b1 > b0:
            # Keep useful timing from near-matches, distributing it across the
            # replaced run when WhisperX split or merged a token.
            for offset in range(a1 - a0):
                source_index = b0 + min(b1 - b0 - 1,
                                        int(offset * (b1 - b0) / (a1 - a0)))
                slots[a0 + offset] = aligned[source_index]

    result: list[dict[str, Any]] = []
    for i, expected in enumerate(expected_words):
        match = slots[i]
        start = match.get("start") if match else None
        end = match.get("end") if match else None
        valid = (isinstance(start, (int, float)) and isinstance(end, (int, float))
                 and end >= start)
        result.append({"word": expected, "start": float(start) if valid else None,
                       "end": float(end) if valid else None,
                       "score": match.get("score") if match else None})

    known = [i for i, item in enumerate(result) if item["start"] is not None]
    if not known:
        step = max(duration - begin, 0.01) / max(len(result), 1)
        for i, item in enumerate(result):
            item["start"], item["end"] = begin + i * step, begin + (i + 1) * step
        return result

    # Give each unaligned run the time between its nearest aligned neighbors.
    cursor = 0
    while cursor < len(result):
        if result[cursor]["start"] is not None:
            cursor += 1
            continue
        first = cursor
        while cursor < len(result) and result[cursor]["start"] is None:
            cursor += 1
        count = cursor - first
        left = float(result[first - 1]["end"]) if first else begin
        right = float(result[cursor]["start"]) if cursor < len(result) else max(duration, left)
        if right < left:
            right = left
        step = (right - left) / count if count else 0.0
        for offset in range(count):
            result[first + offset]["start"] = left + offset * step
            result[first + offset]["end"] = left + (offset + 1) * step
    return result


def timestamp(seconds: float) -> str:
    centiseconds = max(0, round(seconds * 100))
    minutes, rem = divmod(centiseconds, 6000)
    secs, cs = divmod(rem, 100)
    return f"{minutes:02d}:{secs:02d}.{cs:02d}"


def _line(group: list[dict[str, Any]]) -> str:
    """[line start] <start> word <end> <start> word <end> ..."""
    parts = []
    for w in group:
        s = float(w["start"])
        e = max(float(w["end"]), s)
        parts.append(f"<{timestamp(s)}> {w['word']} <{timestamp(e)}>")
    return f"[{timestamp(float(group[0]['start']))}] " + " ".join(parts)


def enhanced_lrc(words: list[dict[str, Any]], line_counts: list[int] | None = None) -> str:
    out: list[str] = []
    if not line_counts:
        # Whisper segments represent phrase/line boundaries.
        grouped: list[tuple[Any, list[dict[str, Any]]]] = []
        for word in words:
            key = word.get("_segment", 0)
            if not grouped or grouped[-1][0] != key:
                grouped.append((key, []))
            grouped[-1][1].append(word)
        for _, group in grouped:
            if group:
                out.append(_line(group))
        return "\n".join(out) + "\n"
    cursor = 0
    for count in line_counts:
        group = words[cursor:cursor + count]
        cursor += count
        if group:
            out.append(_line(group))
    if cursor < len(words):
        out.append(_line(words[cursor:]))
    return "\n".join(out) + "\n"


def generate_lrc_file(audio: str | Path, output_dir: str | Path, model: str = "small",
                      language: str | None = None, lyrics_file: str | Path | None = None,
                      no_vocals: bool = False, save_json: bool = False,
                      progress_callback=None, line_times: list | None = None) -> Path:
    """Run the whole pipeline on one audio file and return the written .lrc path."""
    source = Path(audio).expanduser().resolve()
    if not source.is_file():
        raise ValueError(f"input file does not exist: {source}")
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    lyrics_path = Path(lyrics_file) if lyrics_file else None
    if lyrics_path and not lyrics_path.is_file():
        raise ValueError(f"lyrics file does not exist: {lyrics_path}")
    require_ffmpeg()

    with tempfile.TemporaryDirectory(prefix="lrcvid-") as temporary:
        temp = Path(temporary)
        audio_path = source
        if lyrics_path and alignment_language(read_lyrics(lyrics_path)[0], language) == "bn":
            target_lrc = out_dir / f"{source.stem}.lrc"
            if _echora_command():
                try:
                    if _align_with_echora(source, lyrics_path, target_lrc,
                                          _probe_duration(source), progress_callback):
                        return target_lrc
                except OperationCancelled:
                    raise
                except Exception as exc:
                    print(f"  Echora Kara lyric alignment failed; falling back to WhisperX: {exc}",
                          file=sys.stderr, flush=True)
        if not no_vocals:
            print("  Separating vocals with Demucs (CPU)...", flush=True)
            if progress_callback:
                progress_callback("Separating vocals with Demucs", -1)
            audio_path = demucs_vocals(source, temp, progress_callback)
            if progress_callback:
                progress_callback("Vocal separation complete", 100)
            gc.collect()

        if progress_callback:
            progress_callback("Loading audio and alignment tools", -1)
        import soundfile as sf
        import whisperx

        duration = float(sf.info(str(audio_path)).duration)
        if lyrics_path:
            # Ground-truth lyrics: no need to load the speech-recognition model at all.
            transcript, lyric_counts = read_lyrics(lyrics_path)
            segments = [{"start": 0.0, "end": duration, "text": transcript}]
            expected_lyric_words = transcript.split()
            detected_language = alignment_language(transcript, language)
            lines = [line.strip() for line in lyrics_path.read_text(encoding="utf-8-sig").splitlines()
                     if line.strip()]
            if line_times and len(line_times) == len(lines):
                segments = [{"start": max(0.0, start - 0.3), "end": min(duration, end + 0.3), "text": text}
                            for (start, end), text in zip(line_times, lines) if start < duration]
            else:
                line_times = None
        else:
            print(f"  Loading WhisperX {model} on CPU (int8)...", flush=True)
            if progress_callback:
                progress_callback("Transcribing audio with WhisperX", -1)
            asr = whisperx.load_model(model, "cpu", compute_type="int8", language=language)
            result = asr.transcribe(str(audio_path), language=language, batch_size=1)
            segments = result["segments"]
            detected_language = result.get("language", language or "en")
            lyric_counts = None
            expected_lyric_words = None
            del asr
            gc.collect()

        print("  Aligning word timings...", flush=True)
        if progress_callback:
            if detected_language == "bn":
                progress_callback("Downloading/loading Bengali alignment model (first run only)", -1)
            else:
                progress_callback("Loading language alignment model", -1)
        requested_alignment_language = detected_language
        align_model = metadata = None

        def align_known_segments(current_segments, current_model, current_metadata):
            if line_times and expected_lyric_words is not None:
                words, counts = [], []
                for number, segment in enumerate(current_segments, 1):
                    result = whisperx.align(
                        [dict(segment)], current_model, current_metadata, str(audio_path), "cpu",
                        return_char_alignments=False)
                    expected = segment["text"].split()
                    words += complete_expected_word_times(
                        result.get("segments", []), expected, segment["end"], segment["start"])
                    counts.append(len(expected))
                    if progress_callback:
                        progress_callback("Aligning lyric words line by line",
                                          int(100 * number / len(current_segments)))
                return {"words": words, "counts": counts}

            def report_alignment(percent):
                if progress_callback:
                    progress_callback("Aligning lyric words to audio", int(percent))
            return whisperx.align(
                current_segments, current_model, current_metadata, str(audio_path), "cpu",
                return_char_alignments=False,
                progress_callback=report_alignment if progress_callback else None)

        try:
            align_model, metadata = whisperx.load_align_model(
                language_code=detected_language, device="cpu",
                model_name=ALIGNMENT_MODELS.get(detected_language))
            aligned = align_known_segments(segments, align_model, metadata)
        except Exception as exc:
            if isinstance(exc, OperationCancelled):
                raise
            if detected_language == "en":
                raise
            if requested_alignment_language == "bn":
                command = (".venv/bin/python -c \"from huggingface_hub import snapshot_download; "
                           "snapshot_download('arijitx/wav2vec2-xls-r-300m-bengali')\"")
                print("  Bengali alignment model failed to load or align. Retrying with romanized "
                      "English lyrics. If the model could not download, pre-download it with:\n"
                      f"  {command}\n  Details: {exc}", file=sys.stderr, flush=True)
            else:
                print(f"  {detected_language} alignment failed ({exc}); "
                      "retrying with romanized English lyrics.", file=sys.stderr, flush=True)
            del align_model, metadata
            align_model = metadata = None
            gc.collect()
            segments = [{**segment, "text": romanize_text(str(segment.get("text", "")))}
                        for segment in segments]
            if expected_lyric_words is not None:
                expected_lyric_words = [romanize_text(word) for word in expected_lyric_words]
            detected_language = "en"
            try:
                if progress_callback:
                    progress_callback("Loading English fallback alignment model", -1)
                align_model, metadata = whisperx.load_align_model(language_code="en", device="cpu")
                if progress_callback:
                    progress_callback("Aligning romanized lyrics to audio", -1)
                aligned = align_known_segments(segments, align_model, metadata)
            except Exception as fallback_exc:
                if requested_alignment_language == "bn":
                    raise RuntimeError(
                        "Bengali alignment failed and the English fallback could not load. "
                        f"Check the network or pre-download the Bengali model with: {command}. "
                        f"Fallback error: {fallback_exc}") from fallback_exc
                raise RuntimeError(f"{requested_alignment_language} alignment and English fallback failed: "
                                   f"{fallback_exc}") from fallback_exc
        finally:
            if align_model is not None:
                del align_model
            if metadata is not None:
                del metadata
        gc.collect()

        segs = aligned.get("segments", [])
        if "words" in aligned:
            words, lyric_counts = aligned["words"], aligned["counts"]
        elif expected_lyric_words is not None:
            words = complete_expected_word_times(segs, expected_lyric_words, duration)
        else:
            words = recover_word_times(segs, duration)
        if expected_lyric_words is None and not lyric_counts:
            # recover_word_times drops segment indices; rebuild them by order (phrase = LRC line).
            k = 0
            for segment_index, seg in enumerate(segs):
                for item in seg.get("words", []) or []:
                    if str(item.get("word", "")).strip() and k < len(words):
                        words[k]["_segment"] = segment_index
                        k += 1

        lrc_path = out_dir / f"{source.stem}.lrc"
        if progress_callback:
            progress_callback("Writing word-timed lyrics", -1)
        lrc_path.write_text(romanize_lrc(enhanced_lrc(words, lyric_counts)), encoding="utf-8")
        if save_json:
            clean = [{**{k: v for k, v in w.items() if k != "_segment"},
                      "word": romanize_text(str(w["word"]))} for w in words]
            (out_dir / f"{source.stem}.json").write_text(json.dumps(
                {"audio": source.name, "language": detected_language, "model": model, "words": clean},
                ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if progress_callback:
            progress_callback("Word timing complete", 100)
    return lrc_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_audio", type=Path, help="Input audio file (.mp3 or .m4a)")
    parser.add_argument("-o", "--output-dir", type=Path, default=Path("./output"))
    parser.add_argument("-m", "--model", choices=("tiny", "base", "small", "medium"), default="small")
    parser.add_argument("--no-vocals", action="store_true", help="Skip Demucs vocal separation")
    parser.add_argument("--lyrics-file", type=Path, help="Ground-truth lyrics; skip ASR and align these words")
    parser.add_argument("--save-json", action="store_true", help="Also save aligned word timings as JSON")
    args = parser.parse_args()
    source = args.input_audio.expanduser().resolve()
    if source.suffix.lower() not in {".mp3", ".m4a"}:
        parser.error("input audio must have an .mp3 or .m4a extension")
    try:
        path = generate_lrc_file(source, args.output_dir, args.model, None,
                                 args.lyrics_file, args.no_vocals, args.save_json)
        print(f"Wrote {path}")
        return 0
    except (RuntimeError, subprocess.CalledProcessError, OSError, ValueError, ImportError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
