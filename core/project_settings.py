"""
Project Settings for MeshToTrash Grid Animator
"""

from dataclasses import dataclass

# Default values
DEFAULT_GRID_X = 16
DEFAULT_GRID_Y = 16
DEFAULT_SPACING = 50
DEFAULT_NODE_SIZE = 40
DEFAULT_FPS = 30
DEFAULT_DURATION = 2.0

@dataclass
class ProjectSettings:
    grid_x: int = DEFAULT_GRID_X
    grid_y: int = DEFAULT_GRID_Y
    grid_size: int = DEFAULT_SPACING
    pixel_size: int = DEFAULT_NODE_SIZE
    language: str = "en_US"
    fps: int = DEFAULT_FPS
    duration: float = DEFAULT_DURATION
    
    def __post_init__(self):
        """Validate and clamp values to acceptable ranges"""
        self.grid_x = max(4, min(64, self.grid_x))
        self.grid_y = max(4, min(64, self.grid_y))
        self.grid_size = max(20, min(200, self.grid_size))
        self.pixel_size = max(5, min(100, self.pixel_size))
        self.fps = max(1, min(30, self.fps))  # Updated range: 1-30
        self.duration = max(1.0, min(5.0, self.duration))  # Updated range: 1-5 seconds