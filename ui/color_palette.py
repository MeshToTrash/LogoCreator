"""
Color Palette Widget for MeshToTrash Grid Animator
"""

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtGui import QColor
from typing import List

class ColorPalette(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.colors: List[QColor] = []
        self.color_buttons: List[QPushButton] = []
        self.setFixedHeight(40)
        
        self.layout = QHBoxLayout()
        self.layout.setContentsMargins(5, 5, 5, 5)
        self.layout.setSpacing(2)
        
        # Add label
        label = QLabel("Color Palette:")
        label.setFixedWidth(80)
        label.setStyleSheet("color: #ffffff;")
        self.layout.addWidget(label)
        
        # Add stretch to push colors to left
        self.layout.addStretch()
        
        self.setLayout(self.layout)
        
    def add_color(self, color: QColor):
        """Add color to palette if it doesn't already exist"""
        # Check if color already exists
        for existing_color in self.colors:
            if existing_color.name() == color.name():
                return
                
        self.colors.append(color)
        
        # Create color button
        btn = QPushButton()
        btn.setFixedSize(30, 30)
        btn.setStyleSheet(f"""
            background-color: {color.name()}; 
            border: 1px solid #666;
            border-radius: 3px;
        """)
        btn.clicked.connect(lambda: self.select_color(color))
        btn.setToolTip(f"Color: {color.name()}\nRGB: ({color.red()}, {color.green()}, {color.blue()})")
        
        self.color_buttons.append(btn)
        
        # Insert before stretch (second-to-last position)
        self.layout.insertWidget(self.layout.count() - 1, btn)
        
    def select_color(self, color: QColor):
        """Select color from palette and update main window"""
        if self.main_window:
            self.main_window.canvas.current_color = color
            self.main_window.color_btn.setStyleSheet(f"background-color: {color.name()}; border: 2px solid #666;")
            
    def clear_palette(self):
        """Clear all colors from palette"""
        for btn in self.color_buttons:
            btn.deleteLater()
        self.color_buttons.clear()
        self.colors.clear()