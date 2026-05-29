#!/usr/bin/env python3
"""
MeshToTrash Grid Animator
A grid-based animation tool for creating pixel art animations.
"""

import sys
import logging
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QSettings

from ui.main_window import MainWindow
from ui.localization import Localizer
from core.constants import APP_NAME, APP_VERSION, APP_ORG

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("MeshToTrash")


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(APP_ORG)
    app.setStyle("Fusion")

    localizer = Localizer()

    settings = QSettings(APP_ORG, APP_NAME)
    saved_lang = settings.value("language", "en_US")
    localizer.set_language(saved_lang)

    window = MainWindow(localizer, settings)

    geometry = settings.value("geometry")
    if geometry:
        window.restoreGeometry(geometry)
    else:
        window.resize(1200, 800)

    logger.info("MeshToTrash Grid Animator v%s started.", APP_VERSION)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())