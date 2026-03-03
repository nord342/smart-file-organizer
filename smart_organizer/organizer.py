"""Core file organization logic — sort files into folders by type or date."""

import shutil
from pathlib import Path
from typing import Callable

from .metadata import get_file_type_folder, get_file_date


def _safe_dest(dest: Path) -> Path:
    """Append (1), (2), … to dest if it already exists."""
    if not dest.exists():
        return dest
    stem, suffix, parent = dest.stem, dest.suffix, dest.parent
    counter = 1
    while True:
        candidate = parent / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def organize_by_type(
    source: Path,
    dest_root: Path | None,
    recursive: bool,
    dry_run: bool,
    log: Callable[[str], None],
) -> list[dict]:
    """Move files into subfolders named by type (Images, Documents, …)."""
    results = []
    dest_root = dest_root or source

    pattern = "**/*" if recursive else "*"
    for file in sorted(source.glob(pattern)):
        if not file.is_file():
            continue
        folder_name = get_file_type_folder(file)
        dest_dir = dest_root / folder_name
        dest = _safe_dest(dest_dir / file.name)

        results.append({"src": file, "dest": dest, "action": "move"})
        log(f"  {'[DRY RUN] ' if dry_run else ''}MOVE  {file.relative_to(source)}  →  {dest.relative_to(dest_root)}")

        if not dry_run:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(file), str(dest))

    return results


def organize_by_date(
    source: Path,
    dest_root: Path | None,
    date_format: str,
    recursive: bool,
    prefer_exif: bool,
    dry_run: bool,
    log: Callable[[str], None],
) -> list[dict]:
    """Move files into date-based subfolders (e.g. 2024/03)."""
    results = []
    dest_root = dest_root or source

    pattern = "**/*" if recursive else "*"
    for file in sorted(source.glob(pattern)):
        if not file.is_file():
            continue
        date = get_file_date(file, prefer_exif=prefer_exif)
        folder_name = date.strftime(date_format)
        dest_dir = dest_root / folder_name
        dest = _safe_dest(dest_dir / file.name)

        results.append({"src": file, "dest": dest, "action": "move"})
        log(f"  {'[DRY RUN] ' if dry_run else ''}MOVE  {file.relative_to(source)}  →  {dest.relative_to(dest_root)}")

        if not dry_run:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(file), str(dest))

    return results
