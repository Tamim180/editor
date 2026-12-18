#!/usr/bin/env python3
"""Neon themed desktop interface for lrcvid. Run with: python gui.py"""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import traceback
from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal, Slot, QThread, Property
from PySide6.QtWidgets import QApplication, QFileDialog
from PySide6.QtQml import QQmlApplicationEngine

import audio_sources
import fetcher
import lrc_parser
import main as app
import styles
from operation_control import OperationCancelled, OperationControl


class LogStream:
    """Redirect backend progress into a Qt signal without blocking the window."""
    def __init__(self, signal):
        self.signal = signal
        self.lock = threading.Lock()

    def write(self, text):
        if text:
            self.signal.emit(text)
        return len(text)

    def flush(self):
        pass


class RenderWorker(QObject):
    log = Signal(str)
    progress = Signal(str, int)
    done = Signal(str, "QVariant")
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, config, control):
        super().__init__()
        self.config = config
        self.control = control

    def report_progress(self, stage, value):
        if not stage.startswith("Done ->"):
            self.control.checkpoint()
        self.progress.emit(stage, value)

    @Slot()
    def run(self):
        try:
            with contextlib.redirect_stdout(LogStream(self.log)), contextlib.redirect_stderr(LogStream(self.log)):
                resume_path = self.config.get("resumeProject")
                if resume_path:
                    self.report_progress("Loading saved project for resume", -1)
                    project = app.load_project(str(Path(resume_path).expanduser()))
                    project["workers"] = int(self.config.get("workers", project.get("workers", 1)))
                else:
                    project = self._make_project()
                    app.save_project(project)
                app.run_render(project, progress_callback=self.report_progress,
                               control=self.control, workers=project.get("workers", 1))
            self.done.emit(project["output"], project["style"])
        except OperationCancelled:
            self.cancelled.emit()
        except Exception as exc:
            self.failed.emit(f"{exc}\n\n{traceback.format_exc()}")

    def _make_project(self):
        self.report_progress("Preparing project", -1)
        c = self.config
        source = c.get("source", "lookup")
        lyrics_dir = Path(app.LYRICS_DIR)
        lyrics_dir.mkdir(parents=True, exist_ok=True)
        title = (c.get("projectName") or "").strip()
        if title.lower().endswith(".mp4"):
            title = title[:-4]
        base_title = app.safe_name(title) if title else ""

        if source == "lookup":
            lyric_path, _ = fetcher.fetch_lyrics(c.get("songTitle", "").strip(),
                                                 c.get("artist", "").strip(),
                                                 save_dir=str(lyrics_dir),
                                                 progress_callback=self.report_progress)
            if not lyric_path:
                raise RuntimeError("Couldn't find timed lyrics or alignable LRCLIB lyrics for that song.")
            lyric_path = Path(lyric_path)
            base_title = base_title or app.safe_name(c.get("songTitle", "") or "lyric_video")
        elif source == "lrc":
            lyric_path = Path(c.get("lrcPath", "")).expanduser()
            if not lyric_path.is_file():
                raise ValueError("Choose an existing .lrc file.")
            base_title = base_title or app.safe_name(lyric_path.stem)
        else:
            audio_path = c.get("audioPath", "")
            lyrics_path = Path(c.get("lyricsPath", "")).expanduser()
            if source == "youtube":
                with tempfile.TemporaryDirectory(prefix="lrcvid_gui_audio_") as work:
                    audio_path, video_title = audio_sources.download_youtube_audio(
                        c.get("youtubeUrl", ""), work, progress_callback=self.report_progress)
                    if not audio_path:
                        raise RuntimeError("Could not download audio from that video.")
                    base_title = base_title or app.safe_name(video_title or "youtube_song")
                    lyrics_language = None
                    own_path = c.get("youtubeLrcPath", "").strip()
                    found = None
                    if not own_path:
                        found = fetcher.fetch_lrclib_lyrics(
                            c.get("youtubeSongTitle", "").strip(), c.get("youtubeArtist", "").strip(),
                            progress_callback=self.report_progress)
                    if found:
                        lyrics_text, lyrics_language = found
                    else:
                        own = Path(own_path).expanduser()
                        if not own_path or not own.is_file():
                            raise RuntimeError("LRCLIB has no lyrics for that title and artist. "
                                               "Choose your own .lrc or .txt lyrics file under the YouTube link and run again.")
                        lyrics_text = audio_sources.strip_timestamps(own.read_text(encoding="utf-8", errors="replace"))
                        if not lyrics_text.strip():
                            raise ValueError("The chosen lyrics file has no lyric lines.")
                    generated = audio_sources.align_audio(audio_path, work, lyrics_text=lyrics_text,
                                                          language=lyrics_language, vocals=True,
                                                          progress_callback=self.report_progress)
                    lyric_path = lyrics_dir / f"{base_title}.lrc"
                    shutil.copyfile(generated, lyric_path)
            else:
                if not Path(audio_path).is_file():
                    raise ValueError("Choose a local audio file.")
                base_title = base_title or app.safe_name(Path(audio_path).stem)
                if not lyrics_path.is_file():
                    raise ValueError("Choose a plain text lyrics file (one lyric line per line).")
                with tempfile.TemporaryDirectory(prefix="lrcvid_gui_align_") as work:
                    generated = audio_sources.align_audio(audio_path, work, lyrics_file=lyrics_path,
                                                          vocals=True,
                                                          progress_callback=self.report_progress)
                    lyric_path = lyrics_dir / f"{base_title}.lrc"
                    shutil.copyfile(generated, lyric_path)

        lines, word_synced = lrc_parser.parse_lrc(str(lyric_path))
        self.report_progress("Building video project", 100)
        if not lines:
            raise ValueError("The selected lyrics file contains no readable lyric lines.")
        seed = app.parse_seed(c.get("seed", ""))
        style_mode = c.get("styleMode", "random")
        if style_mode == "random":
            style = app.make_style("random", seed)
            pick = "random"
        elif style_mode == "edit":
            code = styles.EDIT_STYLES.get(c.get("editStyle"), "pen-trail")
            style = app.make_style(code, seed)
            pick = code
        elif style_mode == "template":
            style = styles.load_template(c.get("template", ""))
            pick = style.get("edit")
        else:
            style = styles.get_preset(c.get("preset", "pop-neon"))
            pick = None

        if style.get("edit") and c.get("fxMode") == "manual":
            numeric_int = {"bn", "bg", "emph", "decor.n", "text.stroke", "text.weight"}
            numeric_float = {"hue", "bs", "pen.w", "pen.glow", "decor.size", "decor.alpha",
                             "text.skew", "text.spacing", "tempo", "cam.zoom", "cam.tilt", "cam.shake"}
            overrides = {}
            for key, value in (c.get("fxSelections") or {}).items():
                if value in (None, "", "Random"):
                    continue
                if key in numeric_int:
                    value = int(value)
                elif key in numeric_float:
                    value = float(value)
                overrides[key] = value
            style["fx_mode"] = "manual"
            style["fx_overrides"] = overrides

        name = base_title
        if style.get("edit"):
            name = f"{base_title}_s{re.sub(r'[^A-Za-z0-9_-]+', '_', str(style.get('_seed')))}"
        output_path = os.path.join(app.OUTPUT_DIR, f"{name}.mp4")
        return {
            "title": name, "base_title": base_title, "pick": pick,
            "lrc_path": str(Path(lyric_path).resolve()), "word_synced": word_synced,
            "lines": [line.to_dict() for line in lines], "style": style,
            "width": int(c.get("width", 1920)), "height": int(c.get("height", 1080)),
            "fps": int(c.get("fps", 30)),
            "workers": int(c.get("workers", 1)), "output": output_path,
        }


class GuiBridge(QObject):
    statusChanged = Signal()
    busyChanged = Signal()
    progressChanged = Signal()
    pauseChanged = Signal()
    templatesChanged = Signal()
    logChanged = Signal()
    logMessage = Signal(str)
    completed = Signal(str)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self):
        super().__init__()
        self._busy = False
        self._status = "Ready when you are"
        self._progress_stage = "Waiting to render"
        self._progress_value = 0
        self._log_text = ""
        self._logged_stage = ""
        self.thread = None
        self.worker = None
        self.control = None
        self._current_style = None
        self.root_window = None
        self.logMessage.connect(self.appendLog)
        self.logMessage.connect(self.consumeLog)

    @Property(bool, notify=busyChanged)
    def busy(self):
        return self._busy

    @Property(str, notify=statusChanged)
    def status(self):
        return self._status

    @Property(str, notify=progressChanged)
    def progressStage(self):
        return self._progress_stage

    @Property(int, notify=progressChanged)
    def progressValue(self):
        return self._progress_value

    @Property(bool, notify=pauseChanged)
    def paused(self):
        return bool(self.control and self.control.paused)

    @Property("QVariantList", notify=templatesChanged)
    def templateNames(self):
        return styles.list_templates()

    @Property("QVariantList", notify=templatesChanged)
    def stylePreviews(self):
        root = Path(__file__).resolve().parent / "previews" / "styles"
        previews = []
        for name in styles.EDIT_STYLES:
            key = re.sub(r"[^a-z0-9_-]+", "-", name.lower()).strip("-")
            path = root / f"edit_{key}.png"
            if path.is_file():
                previews.append({"kind": "edit", "name": name,
                                 "source": QUrl.fromLocalFile(str(path)).toString()})
        for name in styles.list_legacy_presets():
            key = re.sub(r"[^a-z0-9_-]+", "-", name.lower()).strip("-")
            path = root / f"classic_{key}.png"
            if path.is_file():
                previews.append({"kind": "classic", "name": name,
                                 "source": QUrl.fromLocalFile(str(path)).toString()})
        return previews

    @Property(str, notify=logChanged)
    def logText(self):
        return self._log_text

    @Property(str, notify=statusChanged)
    def currentStyleName(self):
        if not self._current_style:
            return "current style"
        if self._current_style.get("edit"):
            return app.describe_style(self._current_style)
        return "current style"

    @Slot(str, result=QUrl)
    def fileUrl(self, path):
        return QUrl.fromLocalFile(path) if path else QUrl()

    @Slot()
    def pauseWork(self):
        if self._busy and self.control and not self.control.paused:
            self.control.pause()
            self._status = "Paused"
            self.pauseChanged.emit()
            self.statusChanged.emit()

    @Slot()
    def resumeWork(self):
        if self._busy and self.control and self.control.paused:
            self.control.resume()
            self._status = "Working…"
            self.pauseChanged.emit()
            self.statusChanged.emit()

    @Slot()
    def cancelWork(self):
        if self._busy and self.control:
            self.control.cancel()
            self._status = "Cancelling…"
            self.pauseChanged.emit()
            self.statusChanged.emit()

    @Slot(str, result=str)
    def saveTemplate(self, name):
        if not self._current_style:
            return "There is no completed style to save."
        safe = re.sub(r"[^A-Za-z0-9 _-]+", "_", (name or "")).strip(" _-")
        if not safe:
            return "Enter a template name."
        if safe in styles.list_templates():
            return f"A template named '{safe}' already exists. Choose another name."
        path = styles.save_template(safe, self._current_style)
        self.templatesChanged.emit()
        message = f"Saved template: {path}"
        self.logMessage.emit(message)
        return message

    @Slot()
    def chooseLrc(self):
        path, _ = QFileDialog.getOpenFileName(None, "Choose timed lyrics", str(Path.home()),
                                             "Lyrics files (*.lrc);;All files (*)")
        if path:
            self.logMessage.emit("LRC_PATH:" + path)

    @Slot()
    def chooseAudio(self):
        path, _ = QFileDialog.getOpenFileName(None, "Choose audio", str(Path.home()),
                                             "Audio files (*.mp3 *.m4a *.wav *.flac *.ogg);;All files (*)")
        if path:
            self.logMessage.emit("AUDIO_PATH:" + path)

    @Slot()
    def chooseYoutubeLrc(self):
        path, _ = QFileDialog.getOpenFileName(None, "Choose lyrics for the YouTube audio", str(Path.home()),
                                             "Lyrics files (*.lrc *.txt);;All files (*)")
        if path:
            self.logMessage.emit("YT_LRC_PATH:" + path)

    @Slot()
    def chooseLyrics(self):
        path, _ = QFileDialog.getOpenFileName(None, "Choose plain text lyrics", str(Path.home()),
                                             "Text files (*.txt);;All files (*)")
        if path:
            self.logMessage.emit("LYRICS_PATH:" + path)

    @Slot(int)
    def resumeProject(self, workers=1):
        path, _ = QFileDialog.getOpenFileName(
            None, "Resume a saved lyric video project", app.PROJECTS_DIR,
            "LRCVID projects (*.json);;All files (*)")
        if path:
            self.start({"resumeProject": path, "workers": workers})

    @Slot(str)
    def openOutput(self, path):
        if path and Path(path).exists():
            from PySide6.QtCore import QDesktopServices
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    @Slot(str, int)
    def setProgress(self, stage, value):
        if stage != self._logged_stage:
            self._logged_stage = stage
            self.appendLog(f"\n[{stage}]\n")
        self._progress_stage = stage
        self._progress_value = value
        self.progressChanged.emit()

    @Slot(str)
    def appendLog(self, text):
        if text.startswith(("LRC_PATH:", "AUDIO_PATH:", "LYRICS_PATH:")):
            return
        self._log_text = (self._log_text + text.replace("\r", "\n"))[-40000:]
        self.logChanged.emit()

    @Slot(str)
    def consumeLog(self, message):
        if not self.root_window:
            return
        if message.startswith("LRC_PATH:"):
            self.root_window.setProperty("lrcPath", message[9:])
        elif message.startswith("AUDIO_PATH:"):
            self.root_window.setProperty("audioPath", message[11:])
        elif message.startswith("YT_LRC_PATH:"):
            self.root_window.setProperty("youtubeLrcPath", message[12:])
        elif message.startswith("LYRICS_PATH:"):
            self.root_window.setProperty("lyricsPath", message[12:])
        else:
            clean = " ".join(message.replace("\r", " ").split())
            if clean:
                self.root_window.setProperty("lastLog", clean[-220:])

    @Slot()
    def clearLog(self):
        self._log_text = ""
        self._logged_stage = ""
        self.logChanged.emit()

    @Slot("QVariant")
    def start(self, config):
        if self._busy:
            return
        # QML object literals may arrive as QJSValue (depending on the
        # PySide6 version) rather than an already converted Python dict.
        if hasattr(config, "toVariant"):
            config = config.toVariant()
        if not isinstance(config, dict):
            self._show_failure("Could not read the render settings from the window. Please try again.")
            return
        if config.get("resumeProject"):
            if not Path(config["resumeProject"]).expanduser().is_file():
                self._show_failure("Choose an existing saved project JSON to resume.")
                return
        try:
            workers = int(config.get("workers", 1))
        except (TypeError, ValueError):
            workers = 0
        if not 1 <= workers <= 10:
            self._show_failure("Choose between 1 and 10 Chromium render workers.")
            return
        config["workers"] = workers
        if config.get("source") == "lookup" and (not config.get("songTitle", "").strip()
                                                    or not config.get("artist", "").strip()):
            self._show_failure("Enter both the song title and artist.")
            return
        if config.get("source") == "youtube" and (
                not config.get("youtubeUrl", "").strip()
                or (not config.get("youtubeLrcPath", "").strip()
                    and (not config.get("youtubeSongTitle", "").strip()
                         or not config.get("youtubeArtist", "").strip()))):
            self._show_failure("Enter the YouTube link plus song title and artist, or choose your own lyrics file.")
            return
        self._busy = True
        self.clearLog()
        self.control = OperationControl()
        self._status = "Working…"
        self.setProgress("Starting", -1)
        self.busyChanged.emit()
        self.statusChanged.emit()
        self.thread = QThread()
        self.worker = RenderWorker(config, self.control)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.log.connect(self.logMessage)
        self.worker.progress.connect(self.setProgress)
        self.worker.done.connect(self._done)
        self.worker.failed.connect(self._failed)
        self.worker.cancelled.connect(self._cancelled)
        self.worker.done.connect(self.thread.quit)
        self.worker.failed.connect(self.thread.quit)
        self.worker.cancelled.connect(self.thread.quit)
        self.thread.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.start()

    @Slot(str)
    def _done(self, path, style):
        self._busy = False
        self._current_style = style
        self.control = None
        self._status = "Render complete"
        self.setProgress("Complete", 100)
        self.busyChanged.emit()
        self.statusChanged.emit()
        self.completed.emit(path)

    @Slot(str)
    def _failed(self, message):
        self._show_failure(message)

    def _show_failure(self, message):
        self._busy = False
        self.control = None
        self._status = "Something needs attention"
        self.setProgress("Failed", 0)
        self.busyChanged.emit()
        self.statusChanged.emit()
        self.failed.emit(message)

    @Slot()
    def _cancelled(self):
        self._busy = False
        self.control = None
        self._status = "Cancelled"
        self.setProgress("Cancelled", 0)
        self.pauseChanged.emit()
        self.busyChanged.emit()
        self.statusChanged.emit()
        self.cancelled.emit()


def main():
    app_qt = QApplication(sys.argv)
    app_qt.setApplicationName("LRCVID Studio")
    engine = QQmlApplicationEngine()
    bridge = GuiBridge()
    engine.rootContext().setContextProperty("backend", bridge)
    engine.rootContext().setContextProperty("editStyles", list(styles.EDIT_STYLES))
    engine.rootContext().setContextProperty("presets", styles.list_legacy_presets())

    qml = Path(__file__).parent / "qml" / "Main.qml"
    engine.load(QUrl.fromLocalFile(str(qml)))
    if not engine.rootObjects():
        return 1
    bridge.root_window = engine.rootObjects()[0]
    return app_qt.exec()


if __name__ == "__main__":
    raise SystemExit(main())
