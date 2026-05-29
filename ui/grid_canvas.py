"""
Grid Canvas for MeshToTrash Grid Animator
"""

import math
from enum import Enum, auto
from typing import Tuple

from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor, QImage
from PyQt6.QtWidgets import QWidget

from core.constants import GRID_MARGIN
from core.grid_model import GridModel, ShapeType

MARGIN = GRID_MARGIN


class Tool(Enum):
    CIRCLE = auto()
    SQUARE = auto()
    EMPTY = auto()
    CYCLE = auto()


class BackgroundMode(Enum):
    GRID = auto()
    WHITE = auto()
    TRANSPARENT = auto()


class GridCanvas(QWidget):
    def __init__(self, model: GridModel):
        super().__init__()
        self.model = model
        self.current_tool = Tool.CIRCLE
        self.current_color = QColor(220, 60, 60)
        self.background_mode = BackgroundMode.GRID
        self.custom_bg_color: QColor | None = None
        self.anim_mode = "LEFT_TO_RIGHT"
        self.setMouseTracking(True)
        self.scale_factor = 1.0
        self.setMinimumSize(400, 400)
        self.mouse_pos = QPointF(0, 0)

        # Drag painting
        self.is_painting = False
        self.last_painted_cell = None

        # Preview state
        self.preview_active = False
        self.preview_frame = 0
        self.preview_total = 1

    # ------------------------------------------------------------------
    # Scale / coordinate helpers
    # ------------------------------------------------------------------

    def calculate_scale(self) -> float:
        if self.width() <= 0 or self.height() <= 0:
            return 1.0
        required_w = 2 * MARGIN + (self.model.settings.grid_x - 1) * self.model.settings.grid_size
        required_h = 2 * MARGIN + (self.model.settings.grid_y - 1) * self.model.settings.grid_size
        return min((self.width() - 10) / required_w, (self.height() - 10) / required_h)

    def cell_center(self, r: int, c: int) -> QPointF:
        x = MARGIN + c * self.model.settings.grid_size
        y = MARGIN + r * self.model.settings.grid_size
        return QPointF(x * self.scale_factor, y * self.scale_factor)

    def pos_to_cell(self, x: float, y: float) -> Tuple[int, int] | None:
        canvas_w = 2 * MARGIN + (self.model.settings.grid_x - 1) * self.model.settings.grid_size
        canvas_h = 2 * MARGIN + (self.model.settings.grid_y - 1) * self.model.settings.grid_size
        offset_x = (self.width()  - canvas_w * self.scale_factor) / 2
        offset_y = (self.height() - canvas_h * self.scale_factor) / 2
        gx = (x - offset_x) / self.scale_factor
        gy = (y - offset_y) / self.scale_factor
        col = round((gx - MARGIN) / self.model.settings.grid_size)
        row = round((gy - MARGIN) / self.model.settings.grid_size)
        if 0 <= row < self.model.settings.grid_y and 0 <= col < self.model.settings.grid_x:
            px = MARGIN + col * self.model.settings.grid_size
            py = MARGIN + row * self.model.settings.grid_size
            half = self.model.settings.grid_size // 2
            if abs(gx - px) <= half and abs(gy - py) <= half:
                return (row, col)
        return None

    # ------------------------------------------------------------------
    # Animation progress helper (shared with export)
    # ------------------------------------------------------------------

    def cell_anim_progress(self, row: int, col: int, global_progress: float) -> float:
        mode = self.anim_mode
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
            p = max(0.0, min(1.0, (wave - norm * 0.4) / 0.6))
            return max(0.0, min(1.0, p + abs(math.sin(p * math.pi * 2)) * 0.3))
        return global_progress

    # ------------------------------------------------------------------
    # Mouse events
    # ------------------------------------------------------------------

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.scale_factor = self.calculate_scale()
        self.update()

    def mousePressEvent(self, event):
        if self.preview_active:
            return
        pos = event.position()
        cell = self.pos_to_cell(pos.x(), pos.y())
        if cell is None:
            return
        r, c = cell
        self.is_painting = True
        self.last_painted_cell = (r, c)
        if event.button() == Qt.MouseButton.RightButton:
            self.model.set_cell(r, c, ShapeType.EMPTY, self.current_color)
        else:
            self._paint_cell(r, c)
        self.update()

    def mouseMoveEvent(self, event):
        self.mouse_pos = event.position()
        if not self.is_painting or self.preview_active:
            self.update()
            return
        cell = self.pos_to_cell(event.position().x(), event.position().y())
        if cell is None:
            return
        r, c = cell
        if self.last_painted_cell != (r, c):
            self.last_painted_cell = (r, c)
            if event.buttons() & Qt.MouseButton.RightButton:
                self.model.set_cell(r, c, ShapeType.EMPTY, self.current_color)
            elif event.buttons() & Qt.MouseButton.LeftButton:
                self._paint_cell(r, c)
            self.update()

    def mouseReleaseEvent(self, event):
        self.is_painting = False
        self.last_painted_cell = None

    def _paint_cell(self, r: int, c: int):
        if self.current_tool == Tool.CYCLE:
            self.model.cycle_cell(r, c, self.current_color)
        elif self.current_tool == Tool.CIRCLE:
            self.model.set_cell(r, c, ShapeType.CIRCLE, self.current_color)
        elif self.current_tool == Tool.SQUARE:
            self.model.set_cell(r, c, ShapeType.SQUARE, self.current_color)
        elif self.current_tool == Tool.EMPTY:
            self.model.set_cell(r, c, ShapeType.EMPTY, self.current_color)

    # ------------------------------------------------------------------
    # Rulers
    # ------------------------------------------------------------------

    def _draw_rulers(self, painter: QPainter):
        ruler_color = QColor(100, 100, 100)
        cursor_color = QColor(220, 60, 60)

        canvas_w = 2 * MARGIN + (self.model.settings.grid_x - 1) * self.model.settings.grid_size
        canvas_h = 2 * MARGIN + (self.model.settings.grid_y - 1) * self.model.settings.grid_size
        scaled_w = canvas_w * self.scale_factor
        scaled_h = canvas_h * self.scale_factor
        offset_x = (self.width()  - scaled_w) / 2
        offset_y = (self.height() - scaled_h) / 2
        gmx = int((self.mouse_pos.x() - offset_x) / self.scale_factor)
        gmy = int((self.mouse_pos.y() - offset_y) / self.scale_factor)

        rh = 20
        painter.fillRect(0, 0, int(canvas_w), rh, QColor(50, 50, 50))
        if 0 <= gmx <= canvas_w:
            painter.setPen(QPen(cursor_color, 2))
            painter.drawLine(gmx, 0, gmx, rh)
        painter.setPen(QPen(ruler_color))
        font = painter.font()
        font.setPointSize(7)
        painter.setFont(font)
        for i in range(self.model.settings.grid_x):
            x = MARGIN + i * self.model.settings.grid_size
            painter.drawLine(x, rh - 5, x, rh)
            painter.drawText(x - 5, rh - 8, str(i + 1))

        rw = 20
        painter.fillRect(0, 0, rw, int(canvas_h), QColor(50, 50, 50))
        if 0 <= gmy <= canvas_h:
            painter.setPen(QPen(cursor_color, 2))
            painter.drawLine(0, gmy, rw, gmy)
        painter.setPen(QPen(ruler_color))
        for i in range(self.model.settings.grid_y):
            y = MARGIN + i * self.model.settings.grid_size
            painter.drawLine(rw - 5, y, rw, y)
            painter.drawText(3, y + 4, str(i + 1))

    # ------------------------------------------------------------------
    # Paint
    # ------------------------------------------------------------------

    def paintEvent(self, event):
        self.scale_factor = self.calculate_scale()

        img = QImage(self.size(), QImage.Format.Format_ARGB32)

        # Background fill for canvas display
        if self.custom_bg_color and self.background_mode == BackgroundMode.WHITE:
            img.fill(self.custom_bg_color)
        else:
            img.fill(QColor(43, 43, 43))

        painter = QPainter(img)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

            canvas_w = 2 * MARGIN + (self.model.settings.grid_x - 1) * self.model.settings.grid_size
            canvas_h = 2 * MARGIN + (self.model.settings.grid_y - 1) * self.model.settings.grid_size
            scaled_w = canvas_w * self.scale_factor
            scaled_h = canvas_h * self.scale_factor
            offset_x = (self.width()  - scaled_w) / 2
            offset_y = (self.height() - scaled_h) / 2

            painter.translate(offset_x, offset_y)
            painter.scale(self.scale_factor, self.scale_factor)

            # Rulers (only when not previewing)
            if not self.preview_active:
                self._draw_rulers(painter)

            # Grid lines
            grid_pen = QPen(QColor(80, 80, 80))
            grid_pen.setWidth(max(1, int(1.0 / self.scale_factor)))
            painter.setPen(grid_pen)
            for i in range(self.model.settings.grid_y):
                y = MARGIN + i * self.model.settings.grid_size
                painter.drawLine(MARGIN, y, MARGIN + (self.model.settings.grid_x - 1) * self.model.settings.grid_size, y)
            for i in range(self.model.settings.grid_x):
                x = MARGIN + i * self.model.settings.grid_size
                painter.drawLine(x, MARGIN, x, MARGIN + (self.model.settings.grid_y - 1) * self.model.settings.grid_size)

            # Shapes
            painter.setPen(Qt.PenStyle.NoPen)
            global_progress = (
                self.preview_frame / max(1, self.preview_total - 1)
                if self.preview_active else 1.0
            )

            for r in range(self.model.settings.grid_y):
                for c in range(self.model.settings.grid_x):
                    cell = self.model.cells[r][c]
                    if cell.shape == ShapeType.EMPTY:
                        continue

                    if self.preview_active:
                        lp = self.cell_anim_progress(r, c, global_progress)
                        size = max(1, (self.model.settings.pixel_size - 1) * lp)
                    else:
                        size = self.model.settings.pixel_size

                    x = MARGIN + c * self.model.settings.grid_size
                    y = MARGIN + r * self.model.settings.grid_size
                    rect = QRectF(x - size / 2, y - size / 2, size, size)
                    painter.setBrush(QBrush(cell.color))
                    if cell.shape == ShapeType.CIRCLE:
                        painter.drawEllipse(rect)
                    else:
                        painter.drawRect(rect)

            # Preview overlay — frame counter
            if self.preview_active:
                painter.resetTransform()
                painter.setPen(QColor(220, 60, 60))
                font = painter.font()
                font.setPointSize(9)
                painter.setFont(font)
                painter.drawText(
                    8, self.height() - 8,
                    f"▶  frame {self.preview_frame + 1} / {self.preview_total}"
                )

        finally:
            painter.end()

        screen = QPainter(self)
        try:
            screen.drawImage(0, 0, img)
        finally:
            screen.end()