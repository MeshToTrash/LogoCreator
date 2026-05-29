"""
MeshToTrash Grid Animator - Export Manager
Handles PNG sequence, JPG sequence, MP4 video, and SVG export.
"""

import logging
import math
import os
from typing import Tuple

from PyQt6.QtCore import QCoreApplication, QRectF, QSettings, Qt
from PyQt6.QtGui import QBrush, QColor, QImage, QPainter, QPen
from PyQt6.QtWidgets import (
    QFileDialog, QInputDialog, QMessageBox, QProgressDialog,
)

from core.constants import APP_ORG, GRID_MARGIN
from core.grid_model import ShapeType
from core.metadata import add_jpg_metadata, add_png_metadata, get_export_metadata, usage_tracker
from ui.grid_canvas import BackgroundMode

logger = logging.getLogger("MeshToTrash.Export")

MARGIN = GRID_MARGIN


class ExportManager:
    def __init__(self, main_window):
        self.main_window = main_window
        self.model = main_window.model
        self.canvas = main_window.canvas
        self.localizer = main_window.localizer
        self._settings = QSettings(APP_ORG, "GridAnimator")

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _last_export_dir(self) -> str:
        return self._settings.value("last_export_dir", os.path.expanduser("~/Documents"))

    def _save_export_dir(self, path: str) -> None:
        self._settings.setValue(
            "last_export_dir",
            os.path.dirname(path) if os.path.isfile(path) else path,
        )

    def _bg_mode(self) -> str:
        if self.canvas.background_mode == BackgroundMode.TRANSPARENT:
            return "transparent"
        if self.canvas.background_mode == BackgroundMode.WHITE:
            return "white"
        return "grid"

    def _default_prefix(self) -> str:
        """Derive a filename prefix from the current project name."""
        if self.model.file_path:
            base = os.path.splitext(os.path.basename(self.model.file_path))[0]
            return base
        return "meshtotrash"

    def _ask_prefix(self, format_label: str) -> str | None:
        """Ask the user for a filename prefix. Returns None if cancelled."""
        prefix, ok = QInputDialog.getText(
            self.main_window,
            f"Export {format_label} — File Name",
            "Enter a name prefix for the exported frames:\n"
            "(Files will be saved as  prefix_000.ext, prefix_001.ext, …)",
            text=self._default_prefix(),
        )
        if not ok or not prefix.strip():
            return None
        # Sanitise: strip spaces and characters not safe in filenames
        safe = "".join(c for c in prefix.strip() if c.isalnum() or c in "-_")
        return safe or "frame"

    def _check_overwrite(self, folder: str, prefix: str, ext: str, total: int) -> bool:
        """Warn if any output file already exists. Returns True to proceed."""
        existing = [
            f"{prefix}_{i:03d}.{ext}"
            for i in range(total)
            if os.path.exists(os.path.join(folder, f"{prefix}_{i:03d}.{ext}"))
        ]
        if not existing:
            return True
        reply = QMessageBox.question(
            self.main_window,
            "Files Already Exist",
            f"{len(existing)} file(s) already exist in this folder and will be overwritten.\n\n"
            f"First match: {existing[0]}\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        return reply == QMessageBox.StandardButton.Yes

    def _cell_progress(self, row: int, col: int, global_progress: float, mode: str) -> float:
        """Return 0..1 animation progress for a single cell given global progress."""
        cols = self.model.settings.grid_x
        rows = self.model.settings.grid_y

        if mode == "SINGLE_FRAME":
            return 1.0
        if mode == "ALL_AT_ONCE":
            return global_progress
        if mode == "LEFT_TO_RIGHT":
            return max(0.0, min(1.0, global_progress * cols - col))
        if mode == "RIGHT_TO_LEFT":
            return max(0.0, min(1.0, global_progress * cols - (cols - 1 - col)))
        if mode == "TOP_TO_BOTTOM":
            return max(0.0, min(1.0, global_progress * rows - row))
        if mode == "BOTTOM_TO_TOP":
            return max(0.0, min(1.0, global_progress * rows - (rows - 1 - row)))
        if mode == "SPIRAL":
            cx, cy = cols / 2, rows / 2
            dist = math.hypot(col - cx, row - cy)
            max_dist = math.hypot(cols / 2, rows / 2)
            return max(0.0, min(1.0, global_progress * 1.5 - dist / max_dist))
        if mode == "EXPLOSION":
            cx, cy = cols / 2, rows / 2
            dist = math.hypot(col - cx, row - cy)
            max_dist = math.hypot(cols / 2, rows / 2)
            return max(0.0, min(1.0, global_progress * 1.5 - (1.0 - dist / max_dist)))
        if mode == "METEOR":
            diag = row + col
            max_diag = rows + cols - 2
            norm = diag / max_diag
            wave = global_progress * 1.8
            delay = norm * 0.4
            p = max(0.0, min(1.0, (wave - delay) / 0.6))
            return max(0.0, min(1.0, p + abs(math.sin(p * math.pi * 2)) * 0.3))
        return global_progress

    # ------------------------------------------------------------------
    # Render helpers
    # ------------------------------------------------------------------

    def _make_image(self, img_w: int, img_h: int, bg: str) -> QImage:
        img = QImage(img_w, img_h, QImage.Format.Format_ARGB32)
        img.fill(QColor(0, 0, 0, 0) if bg == "transparent" else QColor(255, 255, 255))
        return img

    def _canvas_size(self) -> Tuple[int, int]:
        s = self.model.settings
        return (
            2 * MARGIN + s.grid_x * s.grid_size,
            2 * MARGIN + s.grid_y * s.grid_size,
        )

    def _draw_grid_lines(self, painter: QPainter) -> None:
        s = self.model.settings
        pen = QPen(QColor(160, 160, 160))
        pen.setWidth(3)
        painter.setPen(pen)
        for i in range(s.grid_y + 1):
            y = MARGIN + i * s.grid_size
            painter.drawLine(MARGIN, y, MARGIN + s.grid_x * s.grid_size, y)
        for i in range(s.grid_x + 1):
            x = MARGIN + i * s.grid_size
            painter.drawLine(x, MARGIN, x, MARGIN + s.grid_y * s.grid_size)

    def _setup_painter(self, painter: QPainter, img_w: int, img_h: int, bg: str) -> None:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        cw, ch = self._canvas_size()
        scale = min(img_w / cw, img_h / ch)
        painter.translate((img_w - cw * scale) / 2, (img_h - ch * scale) / 2)
        painter.scale(scale, scale)
        if bg == "grid":
            self._draw_grid_lines(painter)

    def render_frame(self, frame: int, total: int, export_size=(1920, 1920), bg: str | None = None) -> QImage:
        if bg is None:
            bg = self._bg_mode()
        progress = frame / max(1, total - 1)
        img_w, img_h = export_size
        img = self._make_image(img_w, img_h, bg)
        anim_mode = getattr(self.canvas, "anim_mode", "LEFT_TO_RIGHT")
        painter = QPainter(img)
        try:
            self._setup_painter(painter, img_w, img_h, bg)
            painter.setPen(Qt.PenStyle.NoPen)
            s = self.model.settings
            for r in range(s.grid_y):
                for c in range(s.grid_x):
                    cell = self.model.cells[r][c]
                    if cell.shape == ShapeType.EMPTY:
                        continue
                    lp = self._cell_progress(r, c, progress, anim_mode)
                    sz = 1 + (s.pixel_size - 1) * lp
                    x = MARGIN + c * s.grid_size
                    y = MARGIN + r * s.grid_size
                    rect = QRectF(x - sz / 2, y - sz / 2, sz, sz)
                    painter.setBrush(QBrush(cell.color))
                    if cell.shape == ShapeType.CIRCLE:
                        painter.drawEllipse(rect)
                    else:
                        painter.drawRect(rect)
        finally:
            painter.end()
        return img

    # ------------------------------------------------------------------
    # Progress dialog helper
    # ------------------------------------------------------------------

    def _progress(self, label: str, total: int) -> QProgressDialog:
        dlg = QProgressDialog(label, "Cancel", 0, total, self.main_window)
        dlg.setWindowModality(Qt.WindowModality.WindowModal)
        dlg.setAutoClose(False)
        dlg.show()
        return dlg

    # ------------------------------------------------------------------
    # Export: PNG sequence
    # ------------------------------------------------------------------

    def export_png_sequence(self):
        folder = QFileDialog.getExistingDirectory(
            self.main_window, "Select folder for PNG sequence", self._last_export_dir()
        )
        if not folder:
            return

        prefix = self._ask_prefix("PNG")
        if prefix is None:
            return

        try:
            bg = self._bg_mode()
            total = int(self.model.settings.fps * self.model.settings.duration) + 1

            if not self._check_overwrite(folder, prefix, "png", total):
                return

            meta_base = get_export_metadata("PNG Sequence", getattr(self.canvas, "anim_mode", ""), total)
            meta_base["Background Mode"] = bg
            dlg = self._progress("Exporting PNG frames…", total)

            for i in range(total):
                if dlg.wasCanceled():
                    return
                dlg.setValue(i)
                dlg.setLabelText(f"Exporting frame {i + 1} of {total}…")
                QCoreApplication.processEvents()
                img = self.render_frame(i, total, bg=bg)
                path = os.path.join(folder, f"{prefix}_{i:03d}.png")
                img.save(path, "PNG")
                add_png_metadata(path, {**meta_base, "Frame Number": str(i + 1)})

            dlg.setValue(total)
            dlg.close()
            usage_tracker.track_export("PNG Sequence", getattr(self.canvas, "anim_mode", ""))
            self._save_export_dir(folder)
            logger.info("PNG sequence exported: %d frames → %s/%s_*.png", total, folder, prefix)
            QMessageBox.information(
                self.main_window, self.localizer.tr("export_complete"),
                f"Exported {total} PNG frames to:\n{folder}\n\nFiles: {prefix}_000.png … {prefix}_{total-1:03d}.png",
            )
        except Exception as exc:
            logger.error("PNG export failed: %s", exc)
            QMessageBox.critical(self.main_window, self.localizer.tr("export_error"),
                                 f"Failed to export PNG sequence:\n{exc}")

    # ------------------------------------------------------------------
    # Export: JPG sequence
    # ------------------------------------------------------------------

    def export_jpg_sequence(self):
        folder = QFileDialog.getExistingDirectory(
            self.main_window, "Select folder for JPG sequence", self._last_export_dir()
        )
        if not folder:
            return

        prefix = self._ask_prefix("JPG")
        if prefix is None:
            return

        try:
            bg = self._bg_mode()
            if bg == "transparent":
                bg = "white"
            total = int(self.model.settings.fps * self.model.settings.duration)

            if not self._check_overwrite(folder, prefix, "jpg", total):
                return

            meta_base = get_export_metadata("JPG Sequence", getattr(self.canvas, "anim_mode", ""), total)
            meta_base["Background Mode"] = bg
            dlg = self._progress("Exporting JPG frames…", total)

            for i in range(total):
                if dlg.wasCanceled():
                    return
                dlg.setValue(i)
                dlg.setLabelText(f"Exporting frame {i + 1} of {total}…")
                QCoreApplication.processEvents()
                img = self.render_frame(i, total, bg=bg)
                rgb = QImage(img.size(), QImage.Format.Format_RGB32)
                rgb.fill(QColor(255, 255, 255))
                p = QPainter(rgb)
                p.drawImage(0, 0, img)
                p.end()
                path = os.path.join(folder, f"{prefix}_{i:03d}.jpg")
                rgb.save(path, "JPG", 95)
                add_jpg_metadata(path, {**meta_base, "Frame Number": str(i + 1)})

            dlg.setValue(total)
            dlg.close()
            usage_tracker.track_export("JPG Sequence", getattr(self.canvas, "anim_mode", ""))
            self._save_export_dir(folder)
            logger.info("JPG sequence exported: %d frames → %s/%s_*.jpg", total, folder, prefix)
            QMessageBox.information(
                self.main_window, self.localizer.tr("export_complete"),
                f"Exported {total} JPG frames to:\n{folder}\n\nFiles: {prefix}_000.jpg … {prefix}_{total-1:03d}.jpg",
            )
        except Exception as exc:
            logger.error("JPG export failed: %s", exc)
            QMessageBox.critical(self.main_window, self.localizer.tr("export_error"),
                                 f"Failed to export JPG sequence:\n{exc}")

    # ------------------------------------------------------------------
    # Export: MP4
    # ------------------------------------------------------------------

    def export_mp4(self):
        try:
            from moviepy.video.io.ImageSequenceClip import ImageSequenceClip
            import tempfile
            import shutil
        except ImportError:
            QMessageBox.information(
                self.main_window, "MP4 Export",
                "MP4 export requires MoviePy and is not available in the standalone app.\n\n"
                "Tip: Export as PNG sequence instead — it works directly in\n"
                "After Effects, Premiere, DaVinci Resolve, and most video editors.\n\n"
                "To enable MP4, run from source:\n"
                "  pip install moviepy"
            )
            return

        path, _ = QFileDialog.getSaveFileName(
            self.main_window, "Save MP4 Video",
            os.path.join(self._last_export_dir(), f"{self._default_prefix()}.mp4"),
            "MP4 Video (*.mp4)",
        )
        if not path:
            return

        try:
            bg = self._bg_mode()
            if bg == "transparent":
                bg = "white"
            total = int(self.model.settings.fps * self.model.settings.duration)
            tmp = tempfile.mkdtemp()
            frame_paths = []
            dlg = self._progress("Creating MP4 video…", total + 10)

            for i in range(total):
                if dlg.wasCanceled():
                    shutil.rmtree(tmp)
                    return
                dlg.setValue(i)
                dlg.setLabelText(f"Rendering frame {i + 1} of {total}…")
                QCoreApplication.processEvents()
                img = self.render_frame(i, total, bg=bg)
                fp = os.path.join(tmp, f"frame_{i:03d}.png")
                img.save(fp, "PNG")
                frame_paths.append(fp)

            dlg.setLabelText("Writing video file…")
            dlg.setValue(total + 5)
            QCoreApplication.processEvents()

            clip = ImageSequenceClip(frame_paths, fps=self.model.settings.fps)
            clip.write_videofile(
                path,
                fps=self.model.settings.fps,
                codec="libx264",
                audio=False,
                logger=None,
            )
            shutil.rmtree(tmp)

            dlg.setValue(total + 10)
            dlg.close()
            usage_tracker.track_export("MP4 Video", getattr(self.canvas, "anim_mode", ""))
            self._save_export_dir(path)
            logger.info("MP4 exported → %s", path)
            QMessageBox.information(
                self.main_window, self.localizer.tr("export_complete"),
                f"Video saved to:\n{path}",
            )
        except Exception as exc:
            logger.error("MP4 export failed: %s", exc)
            QMessageBox.critical(self.main_window, self.localizer.tr("export_error"),
                                 f"Failed to export MP4:\n{exc}")

    # ------------------------------------------------------------------
    # Export: SVG (static only)
    # ------------------------------------------------------------------

    def export_svg(self):
        path, _ = QFileDialog.getSaveFileName(
            self.main_window, "Save SVG (Static Frame)",
            os.path.join(self._last_export_dir(), f"{self._default_prefix()}.svg"),
            "SVG Files (*.svg)",
        )
        if not path:
            return
        try:
            s = self.model.settings
            bg = self._bg_mode()
            cw = 2 * MARGIN + s.grid_x * s.grid_size
            ch = 2 * MARGIN + s.grid_y * s.grid_size

            lines = [
                '<?xml version="1.0" encoding="UTF-8"?>',
                f'<svg width="{cw}" height="{ch}" xmlns="http://www.w3.org/2000/svg">',
                "  <!-- Generated by MeshToTrash Grid Animator v1.0 — www.meshtotrash.com -->",
                "  <!-- Note: SVG export is a static snapshot. Use PNG/JPG/MP4 for animation. -->",
            ]
            if bg != "transparent":
                lines.append(f'  <rect width="{cw}" height="{ch}" fill="white"/>')
            if bg == "grid":
                lines.append('  <g stroke="#A0A0A0" stroke-width="2" fill="none">')
                for i in range(s.grid_y + 1):
                    y = MARGIN + i * s.grid_size
                    lines.append(
                        f'    <line x1="{MARGIN}" y1="{y}" '
                        f'x2="{MARGIN + s.grid_x * s.grid_size}" y2="{y}"/>'
                    )
                for i in range(s.grid_x + 1):
                    x = MARGIN + i * s.grid_size
                    lines.append(
                        f'    <line x1="{x}" y1="{MARGIN}" '
                        f'x2="{x}" y2="{MARGIN + s.grid_y * s.grid_size}"/>'
                    )
                lines.append("  </g>")

            for r in range(s.grid_y):
                for c in range(s.grid_x):
                    cell = self.model.cells[r][c]
                    if cell.shape == ShapeType.EMPTY:
                        continue
                    cx = MARGIN + c * s.grid_size + s.grid_size // 2
                    cy = MARGIN + r * s.grid_size + s.grid_size // 2
                    sz = s.pixel_size
                    color = cell.color.name()
                    if cell.shape == ShapeType.CIRCLE:
                        lines.append(f'  <circle cx="{cx}" cy="{cy}" r="{sz / 2}" fill="{color}"/>')
                    else:
                        lines.append(
                            f'  <rect x="{cx - sz/2}" y="{cy - sz/2}" '
                            f'width="{sz}" height="{sz}" fill="{color}"/>'
                        )
            lines.append("</svg>")

            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))

            usage_tracker.track_export("SVG", "Static")
            self._save_export_dir(path)
            logger.info("SVG exported → %s", path)
            QMessageBox.information(
                self.main_window, self.localizer.tr("export_complete"),
                f"SVG saved to:\n{path}\n\n"
                "Note: SVG is a static snapshot of the current frame.\n"
                "For animations, use PNG/JPG sequence or MP4.",
            )
        except Exception as exc:
            logger.error("SVG export failed: %s", exc)
            QMessageBox.critical(self.main_window, self.localizer.tr("export_error"),
                                 f"Failed to export SVG:\n{exc}")