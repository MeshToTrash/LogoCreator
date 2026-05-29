"""
MeshToTrash Grid Animator - Export Metadata
Embeds creator information into exported PNG and JPG files.
"""

import logging
import platform
import uuid
from datetime import datetime

logger = logging.getLogger("MeshToTrash.Metadata")

try:
    from PIL import Image, PngImagePlugin
    import piexif
    _PIL_AVAILABLE = True
except ImportError:
    _PIL_AVAILABLE = False
    logger.warning("Pillow / piexif not found — metadata will not be embedded in exports.")

APP_METADATA = {
    "Software": "MeshToTrash Grid Animator v1.0",
    "Creator": "MeshToTrash",
    "Company": "MeshToTrash Studios",
    "Website": "www.meshtotrash.com",
    "License": "Free for personal and commercial use",
    "Comment": "Created with MeshToTrash Grid Animator — www.meshtotrash.com",
}


def add_png_metadata(image_path: str, additional_data: dict | None = None) -> None:
    """Embed metadata into a PNG file as tEXt chunks."""
    if not _PIL_AVAILABLE:
        return

    metadata = {
        **APP_METADATA,
        "Creation Time": datetime.now().isoformat(),
        "Platform": f"{platform.system()} {platform.release()}",
        "Export ID": str(uuid.uuid4()),
    }
    if additional_data:
        metadata.update(additional_data)

    try:
        img = Image.open(image_path)
        info = PngImagePlugin.PngInfo()
        for key, value in metadata.items():
            info.add_text(key, str(value))
        img.save(image_path, "PNG", pnginfo=info, optimize=True)
        logger.debug("PNG metadata written: %s", image_path)
    except Exception as exc:
        logger.warning("Failed to write PNG metadata (%s): %s", image_path, exc)


def add_jpg_metadata(image_path: str, additional_data: dict | None = None) -> None:
    """Embed EXIF metadata into a JPG file."""
    if not _PIL_AVAILABLE:
        return

    try:
        img = Image.open(image_path)
        exif = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}, "thumbnail": None}
        exif["0th"][piexif.ImageIFD.Software] = APP_METADATA["Software"]
        exif["0th"][piexif.ImageIFD.Artist] = APP_METADATA["Creator"]
        exif["0th"][piexif.ImageIFD.Copyright] = APP_METADATA["License"]
        exif["0th"][piexif.ImageIFD.DateTime] = datetime.now().strftime("%Y:%m:%d %H:%M:%S")

        description = f"Created with {APP_METADATA['Software']} | {APP_METADATA['Website']}"
        if additional_data:
            description += " | " + ", ".join(f"{k}: {v}" for k, v in additional_data.items())
        exif["0th"][piexif.ImageIFD.ImageDescription] = description[:255]

        img.save(image_path, "JPEG", exif=piexif.dump(exif), quality=95, optimize=True)
        logger.debug("JPG EXIF metadata written: %s", image_path)
    except Exception as exc:
        logger.warning("Failed to write JPG metadata (%s): %s", image_path, exc)
        try:
            Image.open(image_path).save(image_path, "JPEG", quality=95, optimize=True)
        except Exception:
            pass


def get_export_metadata(export_type: str, animation_mode: str | None = None,
                        frame_count: int | None = None) -> dict:
    metadata = {"Export Type": export_type, "Export Time": datetime.now().isoformat()}
    if animation_mode:
        metadata["Animation Mode"] = animation_mode
    if frame_count is not None:
        metadata["Frame Count"] = str(frame_count)
    return metadata


class UsageTracker:
    """Lightweight in-session export tracker (anonymous, local only)."""

    def __init__(self):
        self._session_id = str(uuid.uuid4())
        self._start = datetime.now()
        self._exports: list[dict] = []

    def track_export(self, export_type: str, animation_mode: str | None = None) -> None:
        self._exports.append({
            "session": self._session_id,
            "timestamp": datetime.now().isoformat(),
            "type": export_type,
            "animation_mode": animation_mode,
            "platform": platform.system(),
        })
        logger.info("Export tracked: %s (%s)", export_type, animation_mode)

    def session_stats(self) -> dict:
        duration = (datetime.now() - self._start).total_seconds() / 60
        return {
            "session_id": self._session_id,
            "duration_minutes": round(duration, 1),
            "export_count": len(self._exports),
            "export_types": list({e["type"] for e in self._exports}),
        }


usage_tracker = UsageTracker()