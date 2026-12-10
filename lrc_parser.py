"""
lrc_parser.py - Parses .lrc lyric files.

Supports two formats:
  1. Plain LRC   -> [mm:ss.xx]Some line of text          (line-level timing only)
  2. Enhanced LRC (A2) -> [mm:ss.xx]<mm:ss.xx>word <mm:ss.xx>word...  (word-level timing)

We NEVER estimate word timing when only plain LRC is available — if the file
has no inline <mm:ss.xx> word tags, every line comes back with words=None,
and the caller is expected to fall back to line-by-line rendering instead of
guessing.
"""

import re

from romanize import romanize_text

LINE_TS_RE = re.compile(r"\[(\d+):(\d+(?:\.\d+)?)\]")
WORD_TS_RE = re.compile(r"<(\d+):(\d+(?:\.\d+)?)>\s*([^<]*)")


def _ts_to_seconds(mm, ss):
    return int(mm) * 60 + float(ss)


class LyricLine:
    def __init__(self, start, text, words=None, ends=None):
        self.start = start
        self.text = romanize_text(text)
        self.words = ([(t, romanize_text(word)) for t, word in words]
                      if words else None)  # list of (start, word_text) or None
        self.ends = ends     # per-word end times (list, entries may be None) or None
        self.end = None      # filled in afterwards, = next line's start

    def to_dict(self):
        return {
            "start": self.start,
            "end": self.end,
            "text": self.text,
            "words": (
                [{"start": w[0], "text": w[1]} for w in self.words]
                if self.words else None
            ),
            "ends": self.ends,
        }

    @staticmethod
    def from_dict(d):
        words = None
        if d.get("words"):
            words = [(w["start"], w["text"]) for w in d["words"]]
        line = LyricLine(d["start"], d["text"], words, d.get("ends"))
        line.end = d.get("end")
        return line


def parse_lrc(path, default_last_line_duration=3.0):
    """
    Parses an .lrc file (plain or enhanced/A2).
    Returns (lines, is_word_synced) where lines is a list of LyricLine,
    sorted by start time, with .end filled in.
    is_word_synced is True only if AT LEAST ONE line had real inline word
    timestamps - mixed files are treated as word-synced for the lines that
    have it, and the renderer falls back to whole-line reveal for lines
    that don't.
    """
    with open(path, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()

    lines = []
    any_word_synced = False

    for raw in raw_lines:
        raw = raw.rstrip("\n")
        if not raw.strip():
            continue

        m = LINE_TS_RE.match(raw)
        if not m:
            continue  # skip metadata tags like [ar:...], [ti:...], etc.

        line_start = _ts_to_seconds(m.group(1), m.group(2))
        rest = raw[m.end():]

        word_matches = list(WORD_TS_RE.finditer(rest))
        if word_matches:
            words = []
            ends = []
            for wm in word_matches:
                w_start = _ts_to_seconds(wm.group(1), wm.group(2))
                w_text = wm.group(3).strip()
                if w_text:
                    words.append((w_start, w_text))
                    ends.append(None)
                elif words and ends[-1] is None:
                    ends[-1] = w_start   # empty tag = end time of previous word
            full_text = " ".join(w[1] for w in words)
            lines.append(LyricLine(line_start, full_text, words or None, ends if words else None))
            any_word_synced = True
        else:
            text = rest.strip()
            lines.append(LyricLine(line_start, text, words=None))

    lines.sort(key=lambda l: l.start)

    # fill in .end = next line's start (or + default duration for the last line)
    for i, line in enumerate(lines):
        if i + 1 < len(lines):
            line.end = lines[i + 1].start
        else:
            line.end = line.start + default_last_line_duration

    return lines, any_word_synced


def apply_offset(lines, offset_seconds):
    """Shift every timestamp (line + word) by offset_seconds. Negative = earlier."""
    for line in lines:
        line.start = max(0.0, line.start + offset_seconds)
        line.end = max(0.0, line.end + offset_seconds)
        if line.words:
            line.words = [(max(0.0, t + offset_seconds), w) for t, w in line.words]
        if line.ends:
            line.ends = [None if e is None else max(0.0, e + offset_seconds) for e in line.ends]
    return lines


def apply_stretch(lines, ratio):
    """Multiply every timestamp by ratio to correct gradual drift (tempo mismatch)."""
    for line in lines:
        line.start *= ratio
        line.end *= ratio
        if line.words:
            line.words = [(t * ratio, w) for t, w in line.words]
        if line.ends:
            line.ends = [None if e is None else e * ratio for e in line.ends]
    return lines


def fix_line(lines, index, new_start):
    """Manually override a single line's start time (e.g. --fix-line). Keeps order sane."""
    if not (0 <= index < len(lines)):
        raise IndexError(f"No line #{index} (file has {len(lines)} lines)")
    shift = new_start - lines[index].start
    lines[index].start = new_start
    if lines[index].words:
        lines[index].words = [(t + shift, w) for t, w in lines[index].words]
    if lines[index].ends:
        lines[index].ends = [None if e is None else e + shift for e in lines[index].ends]
    # keep end times consistent with neighbors
    if index > 0:
        lines[index - 1].end = new_start
    return lines
