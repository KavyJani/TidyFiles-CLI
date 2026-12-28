from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Set

from .rules import classify_file

UNDO_LOG_NAME = ".tidyfiles_undo.json"


def file_hash(path: Path, chunk_size: int = 8192) -> str:
    """Compute SHA-256 hash of a file in chunks to handle large files safely."""
    sha = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(chunk_size):
            sha.update(chunk)
    return sha.hexdigest()


def unique_destination(dest: Path) -> Path:
    """Prevent overwriting by appending _1, _2, etc. if the file already exists."""
    if not dest.exists():
        return dest

    stem, suffix = dest.stem, dest.suffix
    counter = 1
    while True:
        candidate = dest.parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def _load_log(target_dir: Path) -> List[Dict]:
    log_path = target_dir / UNDO_LOG_NAME
    if not log_path.exists():
        return []
    try:
        return json.loads(log_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def _save_log(target_dir: Path, history: List[Dict]) -> None:
    log_path = target_dir / UNDO_LOG_NAME
    log_path.write_text(json.dumps(history, indent=2), encoding="utf-8")


def organize_directory(
    target_dir: Path,
    by_date: bool = True,
    dry_run: bool = False,
) -> Dict[str, int]:
    """Sort top-level files in target_dir, isolate duplicates, and record an undo log."""
    target_dir = target_dir.resolve()
    if not target_dir.is_dir():
        raise NotADirectoryError(f"{target_dir} is not a valid directory.")

    seen_hashes: Set[str] = set()
    actions: List[Dict[str, str]] = []
    stats = {"moved": 0, "duplicates": 0, "skipped": 0}

    files = [
        p
        for p in sorted(target_dir.iterdir())
        if p.is_file() and p.name != UNDO_LOG_NAME and not p.name.startswith(".")
    ]

    for item in files:
        try:
            digest = file_hash(item)
        except OSError:
            stats["skipped"] += 1
            continue

        if digest in seen_hashes:
            dest_folder = target_dir / "Duplicates"
            stats["duplicates"] += 1
        else:
            seen_hashes.add(digest)
            category = classify_file(item)
            dest_folder = target_dir / category
            if by_date:
                mtime = datetime.fromtimestamp(item.stat().st_mtime)
                dest_folder = dest_folder / mtime.strftime("%Y-%m")
            stats["moved"] += 1

        dest_path = unique_destination(dest_folder / item.name)
        actions.append({"src": str(item), "dst": str(dest_path)})

        if not dry_run:
            dest_folder.mkdir(parents=True, exist_ok=True)
            shutil.move(str(item), str(dest_path))

    if actions and not dry_run:
        history = _load_log(target_dir)
        history.append(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "actions": actions,
            }
        )
        _save_log(target_dir, history)

    return stats


def undo_last_run(target_dir: Path) -> Dict[str, int]:
    """Revert the most recent organize run using the undo log."""
    target_dir = target_dir.resolve()
    history = _load_log(target_dir)
    if not history:
        return {"restored": 0, "missing": 0}

    last_batch = history.pop()
    stats = {"restored": 0, "missing": 0}

    for entry in reversed(last_batch.get("actions", [])):
        src = Path(entry["src"])
        dst = Path(entry["dst"])
        if dst.exists():
            src.parent.mkdir(parents=True, exist_ok=True)
            safe_src = unique_destination(src)
            shutil.move(str(dst), str(safe_src))
            stats["restored"] += 1
        else:
            stats["missing"] += 1

    _save_log(target_dir, history)
    return stats
