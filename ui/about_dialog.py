"""
MeshToTrash Grid Animator - About Dialog
"""

import webbrowser
import logging

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from ui.styles import get_dialog_style
from core.constants import APP_VERSION, WEBSITE_URL

logger = logging.getLogger("MeshToTrash.AboutDialog")


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._main_window = parent
        self.setWindowTitle("About")
        self.setModal(True)
        self.setFixedSize(420, 360)
        self.setStyleSheet(get_dialog_style())
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("MeshToTrash")
        font = QFont()
        font.setPointSize(24)
        font.setBold(True)
        title.setFont(font)
        title.setStyleSheet("color: #0078d4;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Grid Animator")
        sub_font = QFont()
        sub_font.setPointSize(16)
        subtitle.setFont(sub_font)
        subtitle.setStyleSheet("color: #cccccc;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        version = QLabel(f"Version {APP_VERSION} Alpha")
        version.setStyleSheet("color: #aaaaaa;")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version)

        layout.addSpacing(10)

        description = QLabel(
            "Grid-based animation tool for creating pixel art\n"
            "animations, exports, and visual effects.\n\n"
            "Create animated sequences with multiple animation\n"
            "modes and export formats.\n\n"
            "Free software — made with passion for creators."
        )
        description.setStyleSheet("color: #cccccc;")
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description.setWordWrap(True)
        layout.addWidget(description)

        layout.addSpacing(10)

        copyright_label = QLabel("© 2025 MeshToTrash. All rights reserved.")
        copyright_label.setStyleSheet("color: #888888; font-size: 11px;")
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(copyright_label)

        btn_layout = QHBoxLayout()

        update_btn = QPushButton("Check for Updates")
        update_btn.clicked.connect(self._check_updates)

        website_btn = QPushButton("Visit Website")
        website_btn.setObjectName("website")
        website_btn.clicked.connect(self._open_website)

        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)

        btn_layout.addWidget(update_btn)
        btn_layout.addWidget(website_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(ok_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def _open_website(self):
        webbrowser.open(WEBSITE_URL)

    def _check_updates(self):
        try:
            from core.update_checker import check_manually
            check_manually(self)
        except Exception as exc:
            logger.error("Update check failed: %s", exc)
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(
                self, "Updates",
                "Could not connect to update server.\n"
                "Please visit www.meshtotrash.com for the latest version."
            )