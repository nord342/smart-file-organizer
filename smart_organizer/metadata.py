"""Extract metadata (EXIF, file dates, MIME type) from files."""

import os
import mimetypes
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image
    from PIL.ExifTags import TAGS
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

FILE_TYPES = {
    "Images":    {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif",
                  ".webp", ".heic", ".heif", ".raw", ".cr2", ".nef", ".arw",
                  ".dng", ".orf", ".svg", ".ico"},
    "Videos":    {".mp4", ".mov", ".avi", ".mkv", ".m4v", ".wmv", ".flv",
                  ".webm", ".3gp", ".mpg", ".mpeg", ".m2ts", ".ts"},
    "Audio":     {".mp3", ".flac", ".wav", ".m4a", ".aac", ".ogg", ".wma",
                  ".opus", ".aiff", ".alac"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".rtf",
                  ".xls", ".xlsx", ".csv", ".ppt", ".pptx", ".odt", ".ods",
                  ".odp", ".pages", ".numbers", ".key", ".epub"},
    "Archives":  {".zip", ".tar", ".gz", ".bz2", ".xz", ".rar", ".7z",
                  ".tgz", ".tar.gz", ".tar.bz2"},
    "Code":      {".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".css",
                  ".scss", ".java", ".c", ".cpp", ".h", ".hpp", ".go",
                  ".rs", ".rb", ".php", ".swift", ".kt", ".sh", ".bash",
                  ".zsh", ".json", ".yaml", ".yml", ".toml", ".xml",
                  ".sql", ".r", ".m", ".ipynb"},
    "Executables": {".exe", ".dmg", ".pkg", ".deb", ".rpm", ".msi", ".app"},
    "Fonts":     {".ttf", ".otf", ".woff", ".woff2", ".eot"},
}


def get_file_type_folder(path: Path) -> str:
    """Return the category name for a file based on its extension."""
    ext = path.suffix.lower()
    for folder, extensions in FILE_TYPES.items():
        if ext in extensions:
            return folder
    return "Other"


def get_exif_date(path: Path) -> datetime | None:
    """Extract DateTimeOriginal from EXIF data. Returns None if unavailable."""
    if not PIL_AVAILABLE:
        return None
    if path.suffix.lower() not in {".jpg", ".jpeg", ".tiff", ".tif", ".heic", ".heif"}:
        return None
    try:
        img = Image.open(path)
        exif_data = img._getexif()
        if not exif_data:
            return None
        for tag_id, value in exif_data.items():
            tag = TAGS.get(tag_id, tag_id)
            if tag == "DateTimeOriginal":
                return datetime.strptime(value, "%Y:%m:%d %H:%M:%S")
    except Exception:
        return None
    return None


def get_file_date(path: Path, prefer_exif: bool = True) -> datetime:
    """Return the best available date for a file."""
    if prefer_exif:
        exif_date = get_exif_date(path)
        if exif_date:
            return exif_date
    mtime = path.stat().st_mtime
    return datetime.fromtimestamp(mtime)
