"""
UI Styles for MeshToTrash Grid Animator
"""

DARK_THEME = """
QMainWindow {
    background-color: #2b2b2b;
    color: #ffffff;
}

QMenuBar {
    background-color: #2b2b2b;
    color: #ffffff;
    border-bottom: 1px solid #444;
    padding: 0px;
}

QMenuBar::item {
    padding: 6px 12px;
    background-color: transparent;
    color: #cccccc;
}

QMenuBar::item:selected {
    background-color: #3c3c3c;
    color: #ffffff;
}

QMenu {
    background-color: #2b2b2b;
    color: #ffffff;
    border: 1px solid #444;
}

QMenu::item {
    padding: 6px 24px;
}

QMenu::item:selected {
    background-color: #DC3C3C;
    color: #ffffff;
}

QMenu::separator {
    height: 1px;
    background-color: #444;
    margin: 2px 8px;
}

QLabel {
    color: #cccccc;
    font-size: 12px;
}

QComboBox, QSpinBox {
    background-color: #3c3c3c;
    color: #ffffff;
    border: 1px solid #555;
    padding: 4px 8px;
    border-radius: 4px;
    font-size: 12px;
    min-height: 24px;
}

QComboBox:hover, QSpinBox:hover {
    border: 1px solid #888;
    background-color: #444;
}

QComboBox::drop-down {
    border: none;
    width: 20px;
}

QComboBox QAbstractItemView {
    background-color: #2b2b2b;
    color: #ffffff;
    border: 1px solid #555;
    selection-background-color: #DC3C3C;
}

QPushButton {
    background-color: #3c3c3c;
    color: #ffffff;
    border: 1px solid #555;
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 12px;
    min-height: 26px;
}

QPushButton:hover {
    background-color: #4a4a4a;
    border: 1px solid #888;
}

QPushButton:pressed {
    background-color: #222;
}

QPushButton:checked {
    background-color: #DC3C3C;
    border: 1px solid #ff5555;
    color: #ffffff;
}

QPushButton#tool_btn {
    background-color: #3c3c3c;
    border: 1px solid #555;
    border-radius: 4px;
    min-width: 32px;
    max-width: 32px;
    min-height: 32px;
    max-height: 32px;
    padding: 0px;
    font-size: 16px;
}

QPushButton#tool_btn:hover {
    background-color: #4a4a4a;
    border: 1px solid #888;
}

QPushButton#tool_btn:checked {
    background-color: #DC3C3C;
    border: 2px solid #ff6666;
}

QPushButton#eraser_btn {
    background-color: #3c3c3c;
    border: 1px solid #555;
    border-radius: 4px;
    min-width: 32px;
    max-width: 32px;
    min-height: 32px;
    max-height: 32px;
    padding: 0px;
    font-size: 16px;
}

QPushButton#eraser_btn:hover {
    background-color: #4a4a4a;
    border: 1px solid #888;
}

QPushButton#eraser_btn:checked {
    background-color: #DC3C3C;
    border: 2px solid #ff6666;
}

QPushButton#action_btn {
    background-color: #3c3c3c;
    color: #cccccc;
    border: 1px solid #555;
    border-radius: 4px;
    min-width: 70px;
    max-width: 70px;
    min-height: 28px;
    max-height: 28px;
    font-size: 12px;
}

QPushButton#action_btn:hover {
    background-color: #4a4a4a;
    border: 1px solid #888;
    color: #ffffff;
}

QPushButton#titlebar_btn {
    background-color: transparent;
    border: none;
    color: #aaaaaa;
    font-size: 14px;
    min-width: 46px;
    max-width: 46px;
    min-height: 32px;
    max-height: 32px;
    border-radius: 0px;
    padding: 0px;
}

QPushButton#titlebar_btn:hover {
    background-color: #4a4a4a;
    color: #ffffff;
}

QPushButton#close_btn {
    background-color: transparent;
    border: none;
    color: #aaaaaa;
    font-size: 14px;
    min-width: 46px;
    max-width: 46px;
    min-height: 32px;
    max-height: 32px;
    border-radius: 0px;
    padding: 0px;
}

QPushButton#close_btn:hover {
    background-color: #DC3C3C;
    color: #ffffff;
}

QDialog {
    background-color: #2b2b2b;
    color: #ffffff;
}

QScrollArea {
    background-color: #2b2b2b;
    border: none;
}

QFrame {
    border: none;
}

QTextEdit {
    background-color: #3c3c3c;
    color: #ffffff;
    border: 1px solid #555;
    border-radius: 4px;
}

QProgressDialog {
    background-color: #2b2b2b;
    color: #ffffff;
}

QInputDialog {
    background-color: #2b2b2b;
    color: #ffffff;
}

QInputDialog QLineEdit {
    background-color: #3c3c3c;
    color: #ffffff;
    border: 1px solid #555;
    border-radius: 4px;
    padding: 4px;
}
"""

DIALOG_STYLES = """
QDialog {
    background-color: #2b2b2b;
    color: #ffffff;
}
QPushButton {
    background-color: #3c3c3c;
    color: #ffffff;
    border: 1px solid #555;
    padding: 8px 16px;
    border-radius: 4px;
}
QPushButton:hover {
    background-color: #4a4a4a;
    border: 1px solid #888;
}
QPushButton#website, QPushButton#download {
    background-color: #DC3C3C;
    border: 1px solid #ff5555;
}
QPushButton#website:hover, QPushButton#download:hover {
    background-color: #c43030;
}
QLabel {
    color: #ffffff;
}
QTextEdit {
    background-color: #3c3c3c;
    color: #ffffff;
    border: 1px solid #555;
    border-radius: 4px;
}
"""


def get_theme_style(theme_name: str = "dark") -> str:
    return DARK_THEME


def get_dialog_style() -> str:
    return DIALOG_STYLES