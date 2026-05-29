"""
MeshToTrash Grid Animator - Activation System
Requires a one-time email activation for free usage.
"""

import re
import hashlib
import logging
from datetime import datetime

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QLineEdit, QMessageBox, QFrame,
)
from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtGui import QFont

from ui.styles import get_dialog_style
from core.constants import APP_NAME, APP_ORG

logger = logging.getLogger("MeshToTrash.Activation")


class ActivationDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Activation Required")
        self.setModal(True)
        self.setFixedSize(450, 300)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setStyleSheet(get_dialog_style())
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("MeshToTrash Grid Animator")
        font = QFont()
        font.setPointSize(18)
        font.setBold(True)
        title.setFont(font)
        title.setStyleSheet("color: #0078d4;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        info = QLabel(
            "This software is FREE for personal and commercial use.\n\n"
            "To activate, please enter your email address.\n"
            "No spam, no marketing — just activation."
        )
        info.setStyleSheet("color: #cccccc;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setWordWrap(True)
        layout.addWidget(info)

        email_frame = QFrame()
        email_frame.setStyleSheet("background-color: #3c3c3c; border-radius: 8px; padding: 15px;")
        email_layout = QVBoxLayout(email_frame)

        email_label = QLabel("Email Address:")
        email_label.setStyleSheet("color: #ffffff; font-weight: bold;")
        email_layout.addWidget(email_label)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("your.email@domain.com")
        self.email_input.setStyleSheet("""
            QLineEdit {
                background-color: #4a4a4a; color: #ffffff;
                border: 2px solid #666; padding: 8px;
                border-radius: 4px; font-size: 12px;
            }
            QLineEdit:focus { border: 2px solid #0078d4; }
        """)
        email_layout.addWidget(self.email_input)
        layout.addWidget(email_frame)

        terms = QLabel("By activating, you agree to anonymous usage statistics for software improvement.")
        terms.setStyleSheet("color: #888888; font-size: 10px;")
        terms.setAlignment(Qt.AlignmentFlag.AlignCenter)
        terms.setWordWrap(True)
        layout.addWidget(terms)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.activate_btn = QPushButton("Activate")
        self.activate_btn.setObjectName("download")
        self.activate_btn.setMinimumWidth(120)
        self.activate_btn.clicked.connect(self._on_activate)

        exit_btn = QPushButton("Exit")
        exit_btn.setMinimumWidth(120)
        exit_btn.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(exit_btn)
        btn_layout.addWidget(self.activate_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)
        self.email_input.setFocus()

    @staticmethod
    def _validate_email(email: str) -> bool:
        pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
        return re.match(pattern, email.strip()) is not None

    def _on_activate(self):
        email = self.email_input.text().strip()
        if not email:
            QMessageBox.warning(self, "Validation Error", "Please enter your email address.")
            self.email_input.setFocus()
            return
        if not self._validate_email(email):
            QMessageBox.warning(self, "Validation Error", "Please enter a valid email address.")
            self.email_input.setFocus()
            return
        try:
            save_activation(email)
            logger.info("Activation successful for: %s", email)
            QMessageBox.information(
                self, "Activation Successful",
                f"Thank you! MeshToTrash Grid Animator is now activated.\n\n"
                f"Email: {email}\n\nEnjoy creating amazing animations!",
            )
            self.accept()
        except Exception as exc:
            logger.error("Activation failed: %s", exc)
            QMessageBox.critical(self, "Activation Error", f"Failed to activate: {exc}")


def save_activation(email: str) -> None:
    settings = QSettings(APP_ORG, "GridAnimator")
    settings.setValue("activation_email", email)
    settings.setValue("activation_email_hash", hashlib.sha256(email.lower().encode()).hexdigest()[:16])
    settings.setValue("activation_activated", True)
    settings.setValue("activation_date", datetime.now().strftime("%Y-%m-%d"))
    settings.setValue("activation_version", "1.0")
    settings.sync()


def is_activated() -> bool:
    settings = QSettings(APP_ORG, "GridAnimator")
    return settings.value("activation_activated", False, type=bool)


def get_activation_email() -> str:
    settings = QSettings(APP_ORG, "GridAnimator")
    return settings.value("activation_email", "", type=str)


def require_activation(parent=None) -> bool:
    if is_activated():
        return True
    dialog = ActivationDialog(parent)
    return dialog.exec() == QDialog.DialogCode.Accepted


def reset_activation() -> None:
    settings = QSettings(APP_ORG, "GridAnimator")
    for key in ("activation_email", "activation_email_hash", "activation_activated",
                "activation_date", "activation_version"):
        settings.remove(key)
    settings.sync()
    logger.info("Activation reset.")