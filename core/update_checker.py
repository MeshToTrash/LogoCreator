"""
MeshToTrash Grid Animator - Update Checker
Connects to the GitHub API to check for the latest release.
Runs asynchronously to prevent UI freezing.
"""

import json
import logging
import urllib.request
from threading import Thread
from urllib.error import HTTPError, URLError

from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QMessageBox

from core.constants import APP_VERSION, GITHUB_REPO

logger = logging.getLogger("MeshToTrash.UpdateChecker")


class UpdateSignals(QObject):
    # Emits: (update_available, new_version, download_url, release_notes)
    result = pyqtSignal(bool, str, str, str)


class UpdateChecker:
    def __init__(self, current_version: str = APP_VERSION):
        self.current_version = current_version
        self.signals = UpdateSignals()
        self._api_url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"

    def check_async(self) -> None:
        """Start update check in a background thread."""
        thread = Thread(target=self._perform_check, daemon=True)
        thread.start()
        logger.info("Background update check started.")

    def _perform_check(self) -> None:
        try:
            req = urllib.request.Request(
                self._api_url,
                headers={"User-Agent": "MeshToTrash-GridAnimator"},
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())

            latest = data.get("tag_name", "").lstrip("v")
            url = data.get("html_url", "")
            notes = data.get("body", "No release notes provided.")

            if latest and self._is_newer(latest, self.current_version):
                logger.info("New version available: %s", latest)
                self.signals.result.emit(True, latest, url, notes)
            else:
                logger.debug("Application is up to date (v%s).", self.current_version)
                self.signals.result.emit(False, "", "", "")

        except (URLError, HTTPError) as exc:
            logger.warning("Update check failed: %s", exc)
            self.signals.result.emit(False, "", "", "")

    @staticmethod
    def _is_newer(latest: str, current: str) -> bool:
        try:
            return [int(x) for x in latest.split(".")] > [int(x) for x in current.split(".")]
        except ValueError:
            return False


def show_update_dialog(parent, version: str, url: str, notes: str) -> None:
    """Show update available dialog."""
    msg = QMessageBox(parent)
    msg.setWindowTitle("Update Available")
    msg.setText(f"A new version is available: <b>v{version}</b>")
    msg.setInformativeText(
        f"Release notes:\n{notes[:300]}{'...' if len(notes) > 300 else ''}\n\n"
        f"Visit GitHub to download the latest version."
    )
    msg.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg.exec()


def check_on_startup(parent) -> None:
    """Called at startup — silently checks, only shows dialog if update found."""
    checker = UpdateChecker()
    checker.signals.result.connect(
        lambda available, version, url, notes:
            show_update_dialog(parent, version, url, notes) if available else None
    )
    checker.check_async()


def check_manually(parent) -> None:
    """Called from Help menu — shows result either way."""
    checker = UpdateChecker()

    def on_result(available: bool, version: str, url: str, notes: str):
        if available:
            show_update_dialog(parent, version, url, notes)
        else:
            QMessageBox.information(
                parent, "No Updates",
                f"You are running the latest version (v{APP_VERSION})."
            )

    checker.signals.result.connect(on_result)
    checker.check_async()