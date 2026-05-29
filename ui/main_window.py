"""
MeshToTrash Grid Animator - Main Window
"""

import logging
import os
import webbrowser

from PyQt6.QtCore import Qt, QSettings, QTimer, QPoint, QSize
from PyQt6.QtGui import QAction, QColor
from PyQt6.QtWidgets import (
    QColorDialog, QComboBox, QDialog, QFileDialog, QFrame,
    QHBoxLayout, QLabel, QMainWindow, QMessageBox, QMenu, QPushButton,
    QScrollArea, QVBoxLayout, QWidget,
)

from core.constants import APP_NAME, APP_ORG, FILE_EXTENSION, HELP_URL
from core.grid_model import GridModel, ShapeType
from core.project_settings import ProjectSettings
from core.update_checker import check_on_startup, check_manually
from core.metadata import usage_tracker
from ui.about_dialog import AboutDialog
from ui.color_palette import ColorPalette
from ui.export_functions import ExportManager
from ui.grid_canvas import BackgroundMode, GridCanvas, Tool
from ui.localization import Localizer
from ui.settings_dialog import SettingsDialog
from ui.styles import get_theme_style

logger = logging.getLogger("MeshToTrash.MainWindow")


class _DragBar(QWidget):
    """Top bar widget that allows dragging the parent window from any empty area."""

    def __init__(self, window: QMainWindow):
        super().__init__(window)
        self._window = window
        self._drag_pos = QPoint()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = (
                event.globalPosition().toPoint() - self._window.frameGeometry().topLeft()
            )

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and not self._drag_pos.isNull():
            self._window.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self._window.isMaximized():
                self._window.showNormal()
                self._window._max_btn.setText("□")
            else:
                self._window.showMaximized()
                self._window._max_btn.setText("❐")


class _DragSpacer(QWidget):
    """Invisible expanding widget — drag it to move the window, double-click to maximize."""

    def __init__(self, window: QMainWindow):
        super().__init__()
        self._window = window
        self._drag_pos = QPoint()
        from PyQt6.QtWidgets import QSizePolicy
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setCursor(Qt.CursorShape.SizeAllCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = (
                event.globalPosition().toPoint() - self._window.frameGeometry().topLeft()
            )

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and not self._drag_pos.isNull():
            self._window.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self._window.isMaximized():
                self._window.showNormal()
                self._window._max_btn.setText("□")
            else:
                self._window.showMaximized()
                self._window._max_btn.setText("❐")


class MainWindow(QMainWindow):
    def __init__(self, localizer: Localizer, settings: QSettings):
        super().__init__()
        self.localizer = localizer
        self.settings = settings

        project_settings = ProjectSettings()
        project_settings.language = settings.value("language", "en_US")
        self.model = GridModel(project_settings)
        self.canvas = GridCanvas(self.model)
        self.canvas.current_tool = Tool.CIRCLE   # default — no CYCLE
        self.canvas.custom_bg_color = None
        self.export_manager = ExportManager(self)
        self._bg_custom_color = QColor(255, 255, 255)

        # Preview timer
        self._preview_timer = QTimer(self)
        self._preview_timer.timeout.connect(self._preview_tick)
        self._drag_pos = QPoint()

        self.setStyleSheet(get_theme_style("dark"))

        # Fully frameless
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint
        )

        self._setup_ui()
        self._setup_menus()
        self._add_shortcuts()

        QTimer.singleShot(2000, lambda: check_on_startup(self))

    # ------------------------------------------------------------------
    # Drag to move (on the menu bar strip)
    # ------------------------------------------------------------------

    def mousePressEvent(self, event):
        pass

    def mouseMoveEvent(self, event):
        pass

    def mouseDoubleClickEvent(self, event):
        pass

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def _setup_ui(self):
        root = QWidget()
        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Top bar: menubar + window buttons in one strip
        root_layout.addWidget(self._build_top_bar())

        # Toolbar
        root_layout.addWidget(self._build_toolbar())

        # Canvas
        scroll = QScrollArea()
        scroll.setWidget(self.canvas)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background-color: #2b2b2b; border: none;")
        root_layout.addWidget(scroll, 1)

        # Color palette strip
        self.color_palette = ColorPalette(self)
        palette_frame = QFrame()
        pal_layout = QHBoxLayout()
        pal_layout.setContentsMargins(0, 0, 0, 0)
        pal_layout.addWidget(self.color_palette)
        palette_frame.setLayout(pal_layout)
        palette_frame.setStyleSheet(
            "background-color: #1e1e1e; border-top: 1px solid #333;"
        )
        root_layout.addWidget(palette_frame)

        root.setLayout(root_layout)
        self.setCentralWidget(root)

    def _make_menu_btn(self, label: str) -> tuple:
        """Create a flat QPushButton that pops a QMenu on click."""
        MENU_STYLE = """
            QPushButton {
                background: transparent;
                color: #cccccc;
                border: none;
                padding: 0px 14px;
                font-size: 12px;
                min-height: 36px;
                max-height: 36px;
                border-radius: 0px;
            }
            QPushButton:hover, QPushButton:checked {
                background-color: #3a3a3a;
                color: #ffffff;
            }
        """
        MENU_STYLE2 = """
            QMenu {
                background-color: #252525;
                color: #ffffff;
                border: 1px solid #444;
            }
            QMenu::item {
                padding: 7px 28px;
                font-size: 12px;
            }
            QMenu::item:selected {
                background-color: #DC3C3C;
                color: #ffffff;
            }
            QMenu::separator {
                height: 1px;
                background-color: #444;
                margin: 3px 8px;
            }
        """
        btn = QPushButton(label)
        btn.setStyleSheet(MENU_STYLE)
        btn.setCheckable(True)
        menu = QMenu(self)
        menu.setStyleSheet(MENU_STYLE2)

        def show_menu():
            btn.setChecked(True)
            pos = btn.mapToGlobal(btn.rect().bottomLeft())
            menu.exec(pos)
            btn.setChecked(False)

        btn.clicked.connect(show_menu)
        return btn, menu

    def _build_top_bar(self) -> QWidget:
        """Single strip: menu buttons left, drag spacer middle, window controls right."""
        bar = _DragBar(self)
        bar.setFixedHeight(36)
        bar.setStyleSheet("background-color: #252525;")

        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Menu buttons — store menus as self.mb_* for _setup_menus
        self._mb_file_btn, self.mb_file = self._make_menu_btn("File")
        self._mb_export_btn, self.mb_export = self._make_menu_btn("Export")
        self._mb_settings_btn, self.mb_settings = self._make_menu_btn("Settings")
        self._mb_help_btn, self.mb_help = self._make_menu_btn("Help")

        for btn in (self._mb_file_btn, self._mb_export_btn,
                    self._mb_settings_btn, self._mb_help_btn):
            layout.addWidget(btn)

        # Draggable spacer — full remaining width
        spacer = _DragSpacer(self)
        layout.addWidget(spacer)

        # Window control buttons
        WBTN = """
            QPushButton {
                background: transparent; border: none; color: #aaaaaa;
                font-size: 14px; min-width: 46px; max-width: 46px;
                min-height: 36px; max-height: 36px; border-radius: 0px; padding: 0px;
            }
            QPushButton:hover { background-color: #444; color: #fff; }
        """
        CBTN = WBTN + "QPushButton:hover { background-color: #DC3C3C; color: #fff; }"

        min_btn = QPushButton("⎯")
        min_btn.setStyleSheet(WBTN)
        min_btn.setToolTip("Minimize")
        min_btn.clicked.connect(self.showMinimized)

        self._max_btn = QPushButton("□")
        self._max_btn.setStyleSheet(WBTN)
        self._max_btn.setToolTip("Maximize")
        self._max_btn.clicked.connect(self._toggle_maximize)

        close_btn = QPushButton("✕")
        close_btn.setStyleSheet(CBTN)
        close_btn.setToolTip("Close")
        close_btn.clicked.connect(self.close)

        for btn in (min_btn, self._max_btn, close_btn):
            layout.addWidget(btn)

        bar.setLayout(layout)
        return bar

    def _toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
            self._max_btn.setText("□")
        else:
            self.showMaximized()
            self._max_btn.setText("❐")

    def _build_toolbar(self) -> QWidget:
        widget = QWidget()
        widget.setFixedHeight(46)
        widget.setStyleSheet(
            "background-color: #252525;"
        )
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        TOOL_BTN_STYLE = """
            QPushButton {
                background-color: #3c3c3c;
                color: #ffffff;
                border: 1px solid #555;
                border-radius: 4px;
                padding: 0px;
                margin: 0px;
                font-size: 15px;
                min-width: 32px; max-width: 32px;
                min-height: 32px; max-height: 32px;
            }
            QPushButton:hover { background-color: #4a4a4a; border: 1px solid #888; }
            QPushButton:checked { background-color: #DC3C3C; border: 2px solid #ff6666; }
        """

        self.circle_btn = QPushButton("○")
        self.circle_btn.setToolTip("Circle")
        self.circle_btn.setCheckable(True)
        self.circle_btn.setChecked(True)
        self.circle_btn.setFixedSize(32, 32)
        self.circle_btn.setStyleSheet(TOOL_BTN_STYLE)
        self.circle_btn.clicked.connect(lambda: self._set_tool(Tool.CIRCLE))

        self.square_btn = QPushButton("■")
        self.square_btn.setToolTip("Square")
        self.square_btn.setCheckable(True)
        self.square_btn.setFixedSize(32, 32)
        self.square_btn.setStyleSheet(TOOL_BTN_STYLE)
        self.square_btn.clicked.connect(lambda: self._set_tool(Tool.SQUARE))

        self.eraser_btn = QPushButton("⌫")
        self.eraser_btn.setToolTip("Eraser  (right-click also erases)")
        self.eraser_btn.setCheckable(True)
        self.eraser_btn.setFixedSize(32, 32)
        self.eraser_btn.setStyleSheet(TOOL_BTN_STYLE)
        self.eraser_btn.clicked.connect(lambda: self._set_tool(Tool.EMPTY))

        layout.addWidget(self.circle_btn)
        layout.addWidget(self.square_btn)
        layout.addSpacing(10)
        layout.addWidget(self.eraser_btn)

        self._tool_buttons = [self.circle_btn, self.square_btn, self.eraser_btn]

        layout.addSpacing(12)
        layout.addWidget(self._divider())
        layout.addSpacing(12)

        # Color
        color_lbl = QLabel("Color")
        color_lbl.setStyleSheet("color: #777; font-size: 11px;")
        layout.addWidget(color_lbl)
        layout.addSpacing(4)

        self.color_btn = QPushButton()
        self.color_btn.setFixedSize(32, 32)
        self.color_btn.setStyleSheet(
            "background-color: rgb(220,60,60);"
            "border: 2px solid #666; border-radius: 4px;"
            "padding: 0px; margin: 0px;"
            "min-width: 32px; max-width: 32px;"
            "min-height: 32px; max-height: 32px;"
        )
        self.color_btn.setToolTip("Pick drawing color")
        self.color_btn.clicked.connect(self.choose_color)
        layout.addWidget(self.color_btn)

        layout.addSpacing(12)
        layout.addWidget(self._divider())
        layout.addSpacing(12)

        # Animation
        anim_lbl = QLabel("Animation")
        anim_lbl.setStyleSheet("color: #777; font-size: 11px;")
        layout.addWidget(anim_lbl)
        layout.addSpacing(4)

        self.anim_combo = QComboBox()
        self.anim_combo.setFixedWidth(130)
        self.anim_combo.addItems([
            "Single Frame", "All at Once", "Left to Right", "Right to Left",
            "Top to Bottom", "Bottom to Top", "Spiral", "Explosion", "Meteor",
        ])
        self.anim_combo.setCurrentIndex(2)
        self.anim_combo.currentIndexChanged.connect(self._on_anim_changed)
        layout.addWidget(self.anim_combo)

        # Play / Pause button
        PLAY_STYLE = """
            QPushButton {
                background-color: #3c3c3c; color: #ffffff;
                border: 1px solid #555; border-radius: 4px;
                padding: 0px; margin: 0px; font-size: 14px;
                min-width: 32px; max-width: 32px;
                min-height: 32px; max-height: 32px;
            }
            QPushButton:hover { background-color: #4a4a4a; border: 1px solid #888; }
            QPushButton:checked { background-color: #DC3C3C; border: 2px solid #ff6666; }
        """
        self.play_btn = QPushButton("▶")
        self.play_btn.setToolTip("Preview animation")
        self.play_btn.setCheckable(True)
        self.play_btn.setFixedSize(32, 32)
        self.play_btn.setStyleSheet(PLAY_STYLE)
        self.play_btn.clicked.connect(self._toggle_preview)
        layout.addSpacing(6)
        layout.addWidget(self.play_btn)

        layout.addSpacing(12)
        layout.addWidget(self._divider())
        layout.addSpacing(12)

        # Background
        bg_lbl = QLabel("Background")
        bg_lbl.setStyleSheet("color: #777; font-size: 11px;")
        layout.addWidget(bg_lbl)
        layout.addSpacing(4)

        self.bg_combo = QComboBox()
        self.bg_combo.setFixedWidth(120)
        self.bg_combo.addItems(["Grid", "Transparent", "Custom Color"])
        self.bg_combo.currentIndexChanged.connect(self._on_background_changed)
        layout.addWidget(self.bg_combo)

        self.bg_color_btn = QPushButton()
        self.bg_color_btn.setFixedSize(32, 32)
        self.bg_color_btn.setStyleSheet(
            "background-color: #ffffff; border: 2px solid #666; border-radius: 4px;"
        )
        self.bg_color_btn.setToolTip("Pick background color")
        self.bg_color_btn.setVisible(False)
        self.bg_color_btn.clicked.connect(self._pick_bg_color)
        layout.addWidget(self.bg_color_btn)

        layout.addSpacing(12)
        layout.addWidget(self._divider())
        layout.addSpacing(12)

        # Action buttons — fixed equal width
        self.fill_btn   = self._action_btn(self.localizer.tr("fill"),   self.fill_with_current_tool)
        self.clear_btn  = self._action_btn(self.localizer.tr("clear"),  self.clear_grid)
        self.random_btn = self._action_btn(self.localizer.tr("random"), self.random_fill)
        for btn in (self.fill_btn, self.clear_btn, self.random_btn):
            layout.addWidget(btn)

        layout.addStretch()
        widget.setLayout(layout)
        return widget

    @staticmethod
    def _divider() -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setFixedHeight(22)
        sep.setStyleSheet("color: #444;")
        return sep

    @staticmethod
    def _action_btn(label: str, slot) -> QPushButton:
        btn = QPushButton(label)
        btn.setFixedSize(70, 32)
        btn.setStyleSheet("""
            QPushButton {
                background-color: #3c3c3c;
                color: #cccccc;
                border: 1px solid #555;
                border-radius: 4px;
                font-size: 12px;
                padding: 0px;
                margin: 0px;
                min-height: 32px; max-height: 32px;
            }
            QPushButton:hover {
                background-color: #4a4a4a;
                border: 1px solid #888;
                color: #ffffff;
            }
            QPushButton:pressed {
                background-color: #222;
            }
        """)
        btn.clicked.connect(slot)
        return btn

    # ------------------------------------------------------------------
    # Menus
    # ------------------------------------------------------------------

    def _setup_menus(self):
        # File
        self._add_action(self.mb_file, self.localizer.tr("new"),     "Ctrl+N",       self.new_project)
        self.mb_file.addSeparator()
        self._add_action(self.mb_file, "Import Image…",              "Ctrl+I",       self.import_image)
        self.mb_file.addSeparator()
        self._add_action(self.mb_file, self.localizer.tr("open"),    "Ctrl+O",       self.open_project)
        self._add_action(self.mb_file, self.localizer.tr("save"),    "Ctrl+S",       self.save_project)
        self._add_action(self.mb_file, self.localizer.tr("save_as"), "Ctrl+Shift+S", self.save_project_as)
        self.mb_file.addSeparator()
        self._add_action(self.mb_file, self.localizer.tr("reset"),   None,           self.reset_project)
        self.mb_file.addSeparator()
        self._add_action(self.mb_file, self.localizer.tr("exit"),    "Ctrl+Q",       self.close)

        # Export
        self._add_action(self.mb_export, self.localizer.tr("png_sequence"), None, self.export_png)
        self._add_action(self.mb_export, self.localizer.tr("jpg_sequence"), None, self.export_jpg)
        self._add_action(self.mb_export, self.localizer.tr("mp4_video"),    None, self.export_mp4)
        self._add_action(self.mb_export, "SVG (Static)",                    None, self.export_svg)

        # Settings
        self._add_action(self.mb_settings, self.localizer.tr("project_settings"), None, self.show_settings)

        # Help
        self._add_action(self.mb_help, self.localizer.tr("documentation"), "F1", self.show_help)
        self.mb_help.addSeparator()
        self._add_action(self.mb_help, "Check for Updates", None, self._check_updates_manual)
        self.mb_help.addSeparator()
        self._add_action(self.mb_help, "About", None, self.show_about)

    def _add_action(self, menu, label, shortcut=None, slot=None) -> QAction:
        action = QAction(label, self)
        if shortcut:
            action.setShortcut(shortcut)
        if slot:
            action.triggered.connect(slot)
        menu.addAction(action)
        return action

    def _add_shortcuts(self):
        f1 = QAction(self)
        f1.setShortcut("F1")
        f1.triggered.connect(self.show_help)
        self.addAction(f1)

    # ------------------------------------------------------------------
    # Tool selection
    # ------------------------------------------------------------------

    def _set_tool(self, tool: Tool):
        mapping = {
            Tool.CIRCLE: self.circle_btn,
            Tool.SQUARE: self.square_btn,
            Tool.EMPTY:  self.eraser_btn,
        }
        for t, btn in mapping.items():
            btn.setChecked(t == tool)
        self.canvas.current_tool = tool

    # ------------------------------------------------------------------
    # Color / Background
    # ------------------------------------------------------------------

    def choose_color(self):
        color = QColorDialog.getColor(self.canvas.current_color, self)
        if color.isValid():
            self.canvas.current_color = color
            self.color_btn.setStyleSheet(
                f"background-color: {color.name()};"
                "border: 2px solid #666; border-radius: 4px;"
            )
            self.color_palette.add_color(color)

    def _pick_bg_color(self):
        color = QColorDialog.getColor(self._bg_custom_color, self)
        if color.isValid():
            self._bg_custom_color = color
            self.bg_color_btn.setStyleSheet(
                f"background-color: {color.name()};"
                "border: 2px solid #666; border-radius: 4px;"
            )
            self._apply_background()

    def _on_background_changed(self, index: int):
        self.bg_color_btn.setVisible(index == 2)
        self._apply_background()

    def _apply_background(self):
        index = self.bg_combo.currentIndex()
        if index == 0:
            self.canvas.background_mode = BackgroundMode.GRID
            self.canvas.custom_bg_color = None
        elif index == 1:
            self.canvas.background_mode = BackgroundMode.TRANSPARENT
            self.canvas.custom_bg_color = None
        else:
            self.canvas.background_mode = BackgroundMode.WHITE
            self.canvas.custom_bg_color = self._bg_custom_color
        self.canvas.update()

    def _on_anim_changed(self, index: int):
        modes = [
            "SINGLE_FRAME", "ALL_AT_ONCE", "LEFT_TO_RIGHT", "RIGHT_TO_LEFT",
            "TOP_TO_BOTTOM", "BOTTOM_TO_TOP", "SPIRAL", "EXPLOSION", "METEOR",
        ]
        if 0 <= index < len(modes):
            self.canvas.anim_mode = modes[index]

    # ------------------------------------------------------------------
    # Action buttons
    # ------------------------------------------------------------------

    def fill_with_current_tool(self):
        mapping = {
            Tool.CIRCLE: ShapeType.CIRCLE,
            Tool.SQUARE: ShapeType.SQUARE,
            Tool.EMPTY:  ShapeType.EMPTY,
            Tool.CYCLE:  ShapeType.CIRCLE,  # fallback
        }
        shape = mapping.get(self.canvas.current_tool, ShapeType.CIRCLE)
        self.model.fill_all_with_current_tool(shape, self.canvas.current_color)
        self.canvas.update()

    def clear_grid(self):
        self.model.clear()
        self.canvas.update()

    def random_fill(self):
        self.model.generate_random_grid()
        self.canvas.update()

    # ------------------------------------------------------------------
    # File operations
    # ------------------------------------------------------------------

    def new_project(self):
        if self._check_save_changes():
            self.model.new_project()
            self.canvas.update()

    def open_project(self):
        if not self._check_save_changes():
            return
        path, _ = QFileDialog.getOpenFileName(
            self, self.localizer.tr("open"), "",
            f"MeshToTrash Files (*.{FILE_EXTENSION})",
        )
        if path:
            if self.model.load_from_file(path):
                self.canvas.update()
            else:
                QMessageBox.critical(self, self.localizer.tr("error"),
                                     self.localizer.tr("load_error"))

    def save_project(self):
        if self.model.file_path:
            self.model.save_to_file(self.model.file_path)
        else:
            self.save_project_as()

    def save_project_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, self.localizer.tr("save_as"),
            f"project.{FILE_EXTENSION}",
            f"MeshToTrash Files (*.{FILE_EXTENSION})",
        )
        if path:
            self.model.save_to_file(path)

    def reset_project(self):
        if self._check_save_changes():
            self.model.clear()
            self.canvas.update()

    def _check_save_changes(self) -> bool:
        if not self.model.is_modified:
            return True
        reply = QMessageBox.question(
            self, self.localizer.tr("save_changes"),
            self.localizer.tr("save_changes_text"),
            QMessageBox.StandardButton.Save |
            QMessageBox.StandardButton.Discard |
            QMessageBox.StandardButton.Cancel,
        )
        if reply == QMessageBox.StandardButton.Save:
            self.save_project()
            return not self.model.is_modified
        return reply == QMessageBox.StandardButton.Discard

    # ------------------------------------------------------------------
    # Settings / Help / About
    # ------------------------------------------------------------------

    def show_settings(self):
        dialog = SettingsDialog(self.model.settings, self.localizer, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_settings = dialog.get_settings()
            if new_settings.language != self.model.settings.language:
                self.localizer.set_language(new_settings.language)
                self.settings.setValue("language", new_settings.language)
                self.fill_btn.setText(self.localizer.tr("fill"))
                self.clear_btn.setText(self.localizer.tr("clear"))
                self.random_btn.setText(self.localizer.tr("random"))
            self.model.resize_grid(new_settings)
            self.canvas.update()

    def show_help(self):
        webbrowser.open(HELP_URL)

    def _check_updates_manual(self):
        check_manually(self)

    def show_about(self):
        try:
            AboutDialog(self).exec()
        except Exception as exc:
            logger.error("About dialog error: %s", exc)
            QMessageBox.information(self, "About",
                                    "MeshToTrash Grid Animator\nwww.meshtotrash.com")

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def export_png(self):
        try:
            self.export_manager.export_png_sequence()
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", f"PNG export failed:\n{exc}")

    def export_jpg(self):
        try:
            self.export_manager.export_jpg_sequence()
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", f"JPG export failed:\n{exc}")

    def export_mp4(self):
        try:
            self.export_manager.export_mp4()
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", f"MP4 export failed:\n{exc}")

    def export_svg(self):
        try:
            self.export_manager.export_svg()
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", f"SVG export failed:\n{exc}")

    # ------------------------------------------------------------------
    # Window
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # Preview
    # ------------------------------------------------------------------

    def _toggle_preview(self, checked: bool):
        if checked:
            self._start_preview()
        else:
            self._stop_preview()

    def _start_preview(self):
        s = self.model.settings
        total = int(s.fps * s.duration) + 1
        self.canvas.preview_total = total
        self.canvas.preview_frame = 0
        self.canvas.preview_active = True
        self.play_btn.setText("⏸")
        self.play_btn.setChecked(True)
        # interval = 1000ms / fps
        interval = max(16, int(1000 / s.fps))
        self._preview_timer.start(interval)
        self.canvas.update()

    def _stop_preview(self):
        self._preview_timer.stop()
        self.canvas.preview_active = False
        self.canvas.preview_frame = 0
        self.play_btn.setText("▶")
        self.play_btn.setChecked(False)
        self.canvas.update()

    def _preview_tick(self):
        self.canvas.preview_frame += 1
        if self.canvas.preview_frame >= self.canvas.preview_total:
            self.canvas.preview_frame = 0   # loop
        self.canvas.update()

    def import_image(self):
        try:
            from ui.image_import import import_image_to_model
            import_image_to_model(self)
        except Exception as exc:
            logger.error("Image import error: %s", exc)
            QMessageBox.critical(self, "Import Error", f"Image import failed:\n{exc}")

    def closeEvent(self, event):
        if self._check_save_changes():
            self.settings.setValue("geometry", self.saveGeometry())
            logger.info("Application closed.")
            event.accept()
        else:
            event.ignore()