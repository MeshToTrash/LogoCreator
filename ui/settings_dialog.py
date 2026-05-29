"""
Settings Dialog for MeshToTrash Grid Animator - Adobe Style
"""

from PyQt6.QtWidgets import (
    QDialog, QFormLayout, QSpinBox, QComboBox, 
    QDialogButtonBox, QLabel, QVBoxLayout, QHBoxLayout,
    QFrame, QDoubleSpinBox, QListWidget, QStackedWidget,
    QListWidgetItem, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon
from dataclasses import asdict

from core.project_settings import ProjectSettings
from ui.styles import get_dialog_style

class SettingsDialog(QDialog):
    def __init__(self, settings: ProjectSettings, localizer, parent=None):
        super().__init__(parent)
        self.localizer = localizer
        self.setWindowTitle(localizer.tr("project_settings"))
        self.setModal(True)
        self.settings = ProjectSettings(**asdict(settings))  # Copy settings
        
        # Adobe-style larger window
        self.setFixedSize(650, 450)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        
        # Apply theme
        self.setStyleSheet(get_dialog_style() + """
            QListWidget {
                background-color: #2b2b2b;
                border: none;
                color: #ffffff;
                font-size: 12px;
                outline: none;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #444;
                background-color: #2b2b2b;
            }
            QListWidget::item:selected {
                background-color: #0078d4;
                color: #ffffff;
            }
            QListWidget::item:hover {
                background-color: #3c3c3c;
            }
            QStackedWidget {
                background-color: #2b2b2b;
                border-left: 1px solid #444;
            }
        """)
        
        self.setup_ui()
        
    def setup_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Left sidebar menu
        self.menu_list = QListWidget()
        self.menu_list.setFixedWidth(180)
        
        # Add menu items
        items = [
            ("Grid Settings", "⬜"),
            ("Animation", "🎬"), 
            ("Language", "🌍")
        ]
        
        for text, icon in items:
            item = QListWidgetItem(f"{icon} {text}")
            item.setData(Qt.ItemDataRole.UserRole, text)
            self.menu_list.addItem(item)
        
        # Set first item selected
        self.menu_list.setCurrentRow(0)
        self.menu_list.currentRowChanged.connect(self.on_menu_changed)
        
        # Right content area
        self.content_stack = QStackedWidget()
        
        # Create content pages
        self.create_grid_page()
        self.create_animation_page()
        self.create_language_page()
        
        # Layout
        main_layout.addWidget(self.menu_list)
        main_layout.addWidget(self.content_stack, 1)
        
        # Bottom buttons
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(20, 10, 20, 20)
        
        buttons = QDialogButtonBox()
        ok_button = buttons.addButton(QDialogButtonBox.StandardButton.Ok)
        cancel_button = buttons.addButton(QDialogButtonBox.StandardButton.Cancel)
        
        ok_button.setMinimumWidth(100)
        cancel_button.setMinimumWidth(100)
        
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(buttons)
        
        # Main container
        container = QVBoxLayout()
        container.setContentsMargins(0, 0, 0, 0)
        container.setSpacing(0)
        container.addLayout(main_layout, 1)
        container.addLayout(button_layout)
        
        self.setLayout(container)
        
    def create_content_page(self, title: str):
        """Create a standard content page"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Page title
        title_label = QLabel(title)
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #ffffff; margin-bottom: 20px;")
        layout.addWidget(title_label)
        
        page.setLayout(layout)
        return page, layout
        
    def create_grid_page(self):
        """Grid settings page"""
        page, layout = self.create_content_page("Grid Configuration")
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Grid X
        self.grid_x_spin = QSpinBox()
        self.grid_x_spin.setRange(4, 64)
        self.grid_x_spin.setValue(self.settings.grid_x)
        self.grid_x_spin.setKeyboardTracking(False)
        self.grid_x_spin.setMinimumHeight(32)
        form_layout.addRow("Grid Width (4-64):", self.grid_x_spin)
        
        # Grid Y
        self.grid_y_spin = QSpinBox()
        self.grid_y_spin.setRange(4, 64)
        self.grid_y_spin.setValue(self.settings.grid_y)
        self.grid_y_spin.setKeyboardTracking(False)
        self.grid_y_spin.setMinimumHeight(32)
        form_layout.addRow("Grid Height (4-64):", self.grid_y_spin)
        
        # Grid Size
        self.grid_size_spin = QSpinBox()
        self.grid_size_spin.setRange(20, 200)
        self.grid_size_spin.setValue(self.settings.grid_size)
        self.grid_size_spin.setKeyboardTracking(False)
        self.grid_size_spin.setMinimumHeight(32)
        form_layout.addRow("Cell Size (20-200px):", self.grid_size_spin)
        
        # Pixel Size
        self.pixel_size_spin = QSpinBox()
        self.pixel_size_spin.setRange(5, 100)
        self.pixel_size_spin.setValue(self.settings.pixel_size)
        self.pixel_size_spin.setKeyboardTracking(False)
        self.pixel_size_spin.setMinimumHeight(32)
        form_layout.addRow("Shape Size (5-100px):", self.pixel_size_spin)
        
        layout.addLayout(form_layout)
        layout.addStretch()
        
        self.content_stack.addWidget(page)
        
    def create_animation_page(self):
        """Animation settings page"""
        page, layout = self.create_content_page("Animation Settings")
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignTop)
        
        # FPS Setting
        self.fps_spin = QSpinBox()
        self.fps_spin.setRange(1, 30)
        self.fps_spin.setValue(self.settings.fps)
        self.fps_spin.setKeyboardTracking(False)
        self.fps_spin.setMinimumHeight(32)
        form_layout.addRow("Frames Per Second (1-30):", self.fps_spin)
        
        # Duration Setting
        self.duration_spin = QDoubleSpinBox()
        self.duration_spin.setRange(1.0, 5.0)
        self.duration_spin.setValue(self.settings.duration)
        self.duration_spin.setDecimals(1)
        self.duration_spin.setSingleStep(0.5)
        self.duration_spin.setKeyboardTracking(False)
        self.duration_spin.setMinimumHeight(32)
        form_layout.addRow("Duration (1.0-5.0 sec):", self.duration_spin)
        
        # Info label
        info_label = QLabel(
            "Higher FPS creates smoother animations but larger file sizes.\n"
            "Longer duration gives more time for complex animations."
        )
        info_label.setStyleSheet("color: #cccccc; font-size: 11px; margin-top: 20px;")
        info_label.setWordWrap(True)
        
        layout.addLayout(form_layout)
        layout.addWidget(info_label)
        layout.addStretch()
        
        self.content_stack.addWidget(page)
        
    def create_language_page(self):
        """Language settings page"""
        page, layout = self.create_content_page("Language Settings")
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Language selection
        self.lang_combo = QComboBox()
        self.lang_combo.setMinimumHeight(32)
        available_langs = self.localizer.get_available_languages()
        
        for lang in available_langs:
            self.lang_combo.addItem(lang["name"], lang["code"])
            
        # Set current language
        current_index = 0
        for i, lang in enumerate(available_langs):
            if lang["code"] == self.settings.language:
                current_index = i
                break
        self.lang_combo.setCurrentIndex(current_index)
        
        form_layout.addRow("Interface Language:", self.lang_combo)
        
        # Info label
        info_label = QLabel(
            "Language changes take effect after reopening the settings dialog.\n"
            "The application will remember your language preference."
        )
        info_label.setStyleSheet("color: #cccccc; font-size: 11px; margin-top: 20px;")
        info_label.setWordWrap(True)
        
        layout.addLayout(form_layout)
        layout.addWidget(info_label)
        layout.addStretch()
        
        self.content_stack.addWidget(page)
        
    def on_menu_changed(self, index):
        """Handle menu selection change"""
        self.content_stack.setCurrentIndex(index)
        
    def get_settings(self) -> ProjectSettings:
        """Get updated settings from dialog"""
        selected_lang_data = self.lang_combo.currentData()
        
        return ProjectSettings(
            grid_x=self.grid_x_spin.value(),
            grid_y=self.grid_y_spin.value(),
            grid_size=self.grid_size_spin.value(),
            pixel_size=self.pixel_size_spin.value(),
            language=selected_lang_data if selected_lang_data else "en_US",
            fps=self.fps_spin.value(),
            duration=self.duration_spin.value()
        )