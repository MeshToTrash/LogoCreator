"""
MeshToTrash Grid Animator - Image Import
Converts an image to a pixel-art grid using colour quantization.
"""

import logging
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSlider, QFileDialog, QMessageBox, QComboBox, QWidget,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPixmap, QImage

logger = logging.getLogger("MeshToTrash.ImageImport")

try:
    from PIL import Image as PILImage
    PIL_OK = True
except ImportError:
    PIL_OK = False


# ---------------------------------------------------------------------------
# Core conversion logic
# ---------------------------------------------------------------------------

def _center_crop(img: "PILImage.Image") -> "PILImage.Image":
    """Crop image to a square using the centre."""
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top  = (h - side) // 2
    return img.crop((left, top, left + side, top + side))


def _brightness(r: int, g: int, b: int) -> float:
    return 0.299 * r + 0.587 * g + 0.114 * b


def image_to_grid(
    path: str,
    grid_w: int,
    grid_h: int,
    num_colors: int = 16,
    empty_threshold: int = 30,   # brightness 0-255; below this → empty
) -> tuple[list[list[tuple[int, int, int] | None]], list[tuple[int, int, int]]]:
    """
    Load *path*, centre-crop, resize to grid_w × grid_h,
    quantize to *num_colors* colours and return:
      - grid : list[list[RGB tuple or None]]   (None = empty cell)
      - palette : list of RGB tuples used
    """
    img = PILImage.open(path).convert("RGB")
    img = _center_crop(img)
    img = img.resize((grid_w, grid_h), PILImage.LANCZOS)

    # Quantize to num_colors using median-cut (Pillow built-in)
    quantized = img.quantize(colors=num_colors, method=PILImage.Quantize.MEDIANCUT)
    img_rgb = quantized.convert("RGB")

    # Build palette list (only colours actually used)
    pixels = list(img_rgb.getdata())
    used_colors: set[tuple[int, int, int]] = set()
    for px in pixels:
        br = _brightness(*px)
        if br >= empty_threshold:
            used_colors.add(px)

    palette = list(used_colors)

    # Build grid
    grid: list[list[tuple[int, int, int] | None]] = []
    idx = 0
    for r in range(grid_h):
        row: list[tuple[int, int, int] | None] = []
        for c in range(grid_w):
            px = pixels[idx]
            idx += 1
            if _brightness(*px) < empty_threshold:
                row.append(None)   # empty
            else:
                row.append(px)
        grid.append(row)

    return grid, palette


# ---------------------------------------------------------------------------
# Preview widget
# ---------------------------------------------------------------------------

class _PreviewWidget(QLabel):
    """Shows a scaled pixmap of the quantized result."""

    SIZE = 200

    def __init__(self):
        super().__init__()
        self.setFixedSize(self.SIZE, self.SIZE)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("background-color: #1e1e1e; border: 1px solid #444;")
        self.setText("Preview")

    def set_grid(self, grid: list, grid_w: int, grid_h: int):
        img = QImage(grid_w, grid_h, QImage.Format.Format_ARGB32)
        img.fill(QColor(30, 30, 30))
        for r, row in enumerate(grid):
            for c, cell in enumerate(row):
                if cell is not None:
                    img.setPixelColor(c, r, QColor(*cell))
        scaled = img.scaled(
            self.SIZE, self.SIZE,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation,
        )
        pix = QPixmap.fromImage(scaled)
        self.setPixmap(pix)


# ---------------------------------------------------------------------------
# Import dialog
# ---------------------------------------------------------------------------

class ImageImportDialog(QDialog):
    """
    Shows controls for image import and returns a processed grid + palette.
    Usage:
        dlg = ImageImportDialog(grid_w, grid_h, parent=main_window)
        if dlg.exec():
            grid, palette = dlg.result_grid, dlg.result_palette
    """

    def __init__(self, grid_w: int, grid_h: int, parent=None):
        super().__init__(parent)
        self.grid_w = grid_w
        self.grid_h = grid_h
        self._path: str | None = None
        self.result_grid: list | None = None
        self.result_palette: list | None = None

        self.setWindowTitle("Import Image as Pixel Art")
        self.setModal(True)
        self.setFixedSize(480, 460)
        self.setStyleSheet("""
            QDialog { background-color: #2b2b2b; color: #ffffff; }
            QLabel  { color: #cccccc; font-size: 12px; }
            QPushButton {
                background-color: #3c3c3c; color: #ffffff;
                border: 1px solid #555; border-radius: 4px;
                padding: 6px 14px; font-size: 12px;
            }
            QPushButton:hover { background-color: #4a4a4a; border: 1px solid #888; }
            QPushButton#primary {
                background-color: #DC3C3C; border: 1px solid #ff5555;
            }
            QPushButton#primary:hover { background-color: #c43030; }
            QPushButton:disabled { color: #666; border-color: #444; }
            QSlider::groove:horizontal {
                height: 4px; background: #444; border-radius: 2px;
            }
            QSlider::handle:horizontal {
                width: 14px; height: 14px; margin: -5px 0;
                background: #DC3C3C; border-radius: 7px;
            }
            QSlider::sub-page:horizontal { background: #DC3C3C; border-radius: 2px; }
            QComboBox {
                background-color: #3c3c3c; color: #ffffff;
                border: 1px solid #555; border-radius: 4px;
                padding: 4px 8px; font-size: 12px;
            }
            QComboBox QAbstractItemView {
                background-color: #2b2b2b; color: #ffffff;
                selection-background-color: #DC3C3C;
            }
        """)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(14)
        layout.setContentsMargins(24, 24, 24, 24)

        # File picker
        file_row = QHBoxLayout()
        self._path_label = QLabel("No image selected")
        self._path_label.setStyleSheet("color: #888; font-size: 11px;")
        browse_btn = QPushButton("Browse…")
        browse_btn.setFixedWidth(90)
        browse_btn.clicked.connect(self._browse)
        file_row.addWidget(self._path_label, 1)
        file_row.addWidget(browse_btn)
        layout.addLayout(file_row)

        # Preview
        prev_row = QHBoxLayout()
        prev_row.addStretch()
        self._preview = _PreviewWidget()
        prev_row.addWidget(self._preview)
        prev_row.addStretch()
        layout.addLayout(prev_row)

        # Colours slider
        col_row = QHBoxLayout()
        col_lbl = QLabel("Colours:")
        col_lbl.setFixedWidth(80)
        self._col_slider = QSlider(Qt.Orientation.Horizontal)
        self._col_slider.setRange(4, 32)
        self._col_slider.setValue(16)
        self._col_val_lbl = QLabel("16")
        self._col_val_lbl.setFixedWidth(28)
        self._col_slider.valueChanged.connect(
            lambda v: (self._col_val_lbl.setText(str(v)), self._refresh_preview())
        )
        col_row.addWidget(col_lbl)
        col_row.addWidget(self._col_slider)
        col_row.addWidget(self._col_val_lbl)
        layout.addLayout(col_row)

        # Empty threshold slider
        thr_row = QHBoxLayout()
        thr_lbl = QLabel("Skip dark:")
        thr_lbl.setFixedWidth(80)
        self._thr_slider = QSlider(Qt.Orientation.Horizontal)
        self._thr_slider.setRange(0, 120)
        self._thr_slider.setValue(30)
        self._thr_val_lbl = QLabel("30")
        self._thr_val_lbl.setFixedWidth(28)
        self._thr_slider.valueChanged.connect(
            lambda v: (self._thr_val_lbl.setText(str(v)), self._refresh_preview())
        )
        thr_row.addWidget(thr_lbl)
        thr_row.addWidget(self._thr_slider)
        thr_row.addWidget(self._thr_val_lbl)
        layout.addLayout(thr_row)

        # Info
        self._info_lbl = QLabel(f"Grid: {self.grid_w} × {self.grid_h} cells")
        self._info_lbl.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(self._info_lbl)

        layout.addStretch()

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        self._import_btn = QPushButton("Import")
        self._import_btn.setObjectName("primary")
        self._import_btn.setEnabled(False)
        self._import_btn.clicked.connect(self._do_import)
        btn_row.addWidget(cancel_btn)
        btn_row.addSpacing(8)
        btn_row.addWidget(self._import_btn)
        layout.addLayout(btn_row)

        self.setLayout(layout)

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.webp *.tiff *.gif)"
        )
        if not path:
            return
        self._path = path
        # Show shortened path
        import os
        self._path_label.setText(os.path.basename(path))
        self._path_label.setStyleSheet("color: #cccccc; font-size: 11px;")
        self._import_btn.setEnabled(True)
        self._refresh_preview()

    def _refresh_preview(self):
        if not self._path:
            return
        try:
            grid, _ = image_to_grid(
                self._path,
                self.grid_w, self.grid_h,
                num_colors=self._col_slider.value(),
                empty_threshold=self._thr_slider.value(),
            )
            self._preview.set_grid(grid, self.grid_w, self.grid_h)
            filled = sum(1 for row in grid for cell in row if cell is not None)
            total = self.grid_w * self.grid_h
            self._info_lbl.setText(
                f"Grid: {self.grid_w} × {self.grid_h}  —  "
                f"{filled} / {total} cells filled"
            )
        except Exception as exc:
            logger.warning("Preview failed: %s", exc)
            self._info_lbl.setText(f"Preview error: {exc}")

    def _do_import(self):
        if not self._path:
            return
        try:
            grid, palette = image_to_grid(
                self._path,
                self.grid_w, self.grid_h,
                num_colors=self._col_slider.value(),
                empty_threshold=self._thr_slider.value(),
            )
            self.result_grid = grid
            self.result_palette = palette
            self.accept()
        except Exception as exc:
            logger.error("Import failed: %s", exc)
            QMessageBox.critical(self, "Import Error", f"Failed to import image:\n{exc}")


# ---------------------------------------------------------------------------
# Helper called from MainWindow
# ---------------------------------------------------------------------------

def import_image_to_model(main_window) -> bool:
    """
    Opens the import dialog, applies result to model and canvas.
    Returns True if import was applied.
    """
    if not PIL_OK:
        QMessageBox.critical(
            main_window, "Missing Dependency",
            "Pillow is required for image import.\n"
            "It should already be installed — try:\n  pip install Pillow",
        )
        return False

    s = main_window.model.settings
    dlg = ImageImportDialog(s.grid_x, s.grid_y, parent=main_window)
    if dlg.exec() != QDialog.DialogCode.Accepted:
        return False

    grid = dlg.result_grid
    palette = dlg.result_palette
    model = main_window.model
    canvas = main_window.canvas

    from core.grid_model import ShapeType
    from ui.grid_canvas import Tool

    # Determine shape from current tool
    tool = canvas.current_tool
    if tool == Tool.SQUARE:
        shape = ShapeType.SQUARE
    else:
        shape = ShapeType.CIRCLE   # default / cycle / eraser → circle

    # Apply to model
    model.clear()
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell is not None:
                color = QColor(*cell)
                model.set_cell(r, c, shape, color)

    # Add palette colours to the colour palette widget
    for rgb in palette:
        main_window.color_palette.add_color(QColor(*rgb))

    canvas.update()
    logger.info(
        "Image imported: %d × %d, %d colours, %d cells filled",
        s.grid_x, s.grid_y, len(palette),
        sum(1 for row in grid for cell in row if cell is not None),
    )
    return True