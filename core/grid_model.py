"""
Grid Model for MeshToTrash Grid Animator
"""

import json
import random
from typing import List, Dict, Any
from dataclasses import asdict
from enum import Enum, auto

from PyQt6.QtGui import QColor

from core.project_settings import ProjectSettings

APP_VERSION = "1.0"

class ShapeType(Enum):
    EMPTY = auto()
    CIRCLE = auto()
    SQUARE = auto()

class Cell:
    def __init__(self, shape: ShapeType = ShapeType.EMPTY, color: QColor = None):
        self.shape = shape
        self.color = color if color else QColor(220, 60, 60)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize cell to dictionary"""
        return {
            'shape': self.shape.name,
            'color': [self.color.red(), self.color.green(), self.color.blue(), self.color.alpha()]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Cell':
        """Deserialize cell from dictionary"""
        shape = ShapeType[data['shape']]
        color_values = data['color']
        color = QColor(*color_values)
        return cls(shape=shape, color=color)

class GridModel:
    def __init__(self, settings: ProjectSettings):
        self.settings = settings
        self.cells: List[List[Cell]] = []
        self.original_state = None
        self.file_path = None
        self.is_modified = False
        self._init_grid()

    def _init_grid(self):
        """Initialize grid with empty cells"""
        self.cells = [[Cell() for _ in range(self.settings.grid_x)] 
                      for _ in range(self.settings.grid_y)]

    def resize_grid(self, new_settings: ProjectSettings):
        """Resize grid while preserving existing data"""
        old_cells = self.cells
        old_x, old_y = self.settings.grid_x, self.settings.grid_y
        
        self.settings = new_settings
        self._init_grid()
        
        # Copy existing data
        for r in range(min(old_y, new_settings.grid_y)):
            for c in range(min(old_x, new_settings.grid_x)):
                self.cells[r][c] = old_cells[r][c]
        
        self.is_modified = True

    def set_cell(self, r: int, c: int, shape: ShapeType, color: QColor):
        """Set cell at position r,c"""
        if 0 <= r < self.settings.grid_y and 0 <= c < self.settings.grid_x:
            self.cells[r][c].shape = shape
            if shape != ShapeType.EMPTY:
                self.cells[r][c].color = QColor(color)
            self.is_modified = True

    def cycle_cell(self, r: int, c: int, color: QColor):
        """Cycle through cell shapes at position r,c"""
        if 0 <= r < self.settings.grid_y and 0 <= c < self.settings.grid_x:
            cur = self.cells[r][c].shape
            if cur == ShapeType.EMPTY:
                self.set_cell(r, c, ShapeType.CIRCLE, color)
            elif cur == ShapeType.CIRCLE:
                self.set_cell(r, c, ShapeType.SQUARE, color)
            else:
                self.set_cell(r, c, ShapeType.EMPTY, color)

    def clear(self):
        """Clear all cells"""
        for r in range(self.settings.grid_y):
            for c in range(self.settings.grid_x):
                self.cells[r][c] = Cell()
        self.is_modified = True

    def new_project(self):
        """Start new project"""
        self.clear()
        self.file_path = None
        self.is_modified = False

    def generate_random_grid(self):
        """Generate random grid"""
        shapes = [ShapeType.CIRCLE, ShapeType.SQUARE]
        colors = [
            QColor(220, 60, 60), QColor(60, 220, 60), QColor(60, 60, 220),
            QColor(220, 220, 60), QColor(220, 60, 220), QColor(60, 220, 220),
        ]
        
        for r in range(self.settings.grid_y):
            for c in range(self.settings.grid_x):
                if random.random() < 0.7:
                    shape = random.choice(shapes)
                    color = random.choice(colors)
                    self.set_cell(r, c, shape, color)
                else:
                    self.set_cell(r, c, ShapeType.EMPTY, QColor())

    def fill_all_with_current_tool(self, shape: ShapeType, color: QColor):
        """Fill all with current tool shape"""
        if shape == ShapeType.EMPTY:  # Allow empty fill
            for r in range(self.settings.grid_y):
                for c in range(self.settings.grid_x):
                    self.set_cell(r, c, shape, color)
        elif shape in [ShapeType.CIRCLE, ShapeType.SQUARE]:
            for r in range(self.settings.grid_y):
                for c in range(self.settings.grid_x):
                    self.set_cell(r, c, shape, color)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize project to dictionary"""
        return {
            'version': APP_VERSION,
            'settings': asdict(self.settings),
            'cells': [[cell.to_dict() for cell in row] for row in self.cells]
        }

    def from_dict(self, data: Dict[str, Any]):
        """Load project from dictionary"""
        # Load settings
        settings_data = data.get('settings', {})
        self.settings = ProjectSettings(**settings_data)
        
        # Load cells
        cells_data = data.get('cells', [])
        self._init_grid()
        
        for r, row_data in enumerate(cells_data):
            if r >= self.settings.grid_y:
                break
            for c, cell_data in enumerate(row_data):
                if c >= self.settings.grid_x:
                    break
                self.cells[r][c] = Cell.from_dict(cell_data)
        
        self.is_modified = False

    def save_to_file(self, file_path: str) -> bool:
        """Save project to .mtt file"""
        try:
            data = self.to_dict()
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2)
            self.file_path = file_path
            self.is_modified = False
            return True
        except Exception as e:
            print(f"Save error: {e}")
            return False

    def load_from_file(self, file_path: str) -> bool:
        """Load project from .mtt file"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            self.from_dict(data)
            self.file_path = file_path
            return True
        except Exception as e:
            print(f"Load error: {e}")
            return False