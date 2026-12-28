from pathlib import Path

CATEGORY_MAP = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".heic"},
    "Documents": {".pdf", ".docx", ".doc", ".txt", ".md", ".rtf", ".odt"},
    "Spreadsheets": {".xlsx", ".xls", ".csv", ".ods"},
    "Presentations": {".pptx", ".ppt", ".key"},
    "Archives": {".zip", ".tar", ".gz", ".rar", ".7z"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg"},
    "Videos": {".mp4", ".mkv", ".mov", ".avi", ".webm"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".sql", ".sh", ".yml", ".yaml"},
    "Installers": {".exe", ".msi", ".dmg", ".pkg", ".deb", ".appimage"},
}

SCREENSHOT_KEYWORDS = ("screenshot", "screen shot", "snip", "capture")


def classify_file(file_path: Path) -> str:
    """Return the category folder name for a given file."""
    name_lower = file_path.name.lower()
    ext = file_path.suffix.lower()

    if ext in CATEGORY_MAP["Images"] and any(k in name_lower for k in SCREENSHOT_KEYWORDS):
        return "Screenshots"

    for category, extensions in CATEGORY_MAP.items():
        if ext in extensions:
            return category

    return "Other"
