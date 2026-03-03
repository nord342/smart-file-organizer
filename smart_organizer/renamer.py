"""Bulk file renaming — pattern templates, date formatting, EXIF support."""

import re
from pathlib import Path
from typing import Callable

from .metadata import get_file_date


def _build_name(template: str, file: Path, index: int, date, counter_pad: int) -> str:
    """
    Expand a naming template into a concrete filename (no extension).

    Available tokens:
        {name}      original filename without extension
        {ext}       file extension without dot
        {date}      full date as YYYY-MM-DD
        {year}      4-digit year
        {month}     2-digit month
        {day}       2-digit day
        {hour}      2-digit hour
        {minute}    2-digit minute
        {second}    2-digit second
        {counter}   zero-padded counter (width set by --counter-pad)
        {index}     same as counter but always 4-wide
    """
    pad = str(index).zfill(counter_pad)
    replacements = {
        "{name}":    file.stem,
        "{ext}":     file.suffix.lstrip("."),
        "{date}":    date.strftime("%Y-%m-%d"),
        "{year}":    date.strftime("%Y"),
        "{month}":   date.strftime("%m"),
        "{day}":     date.strftime("%d"),
        "{hour}":    date.strftime("%H"),
        "{minute}":  date.strftime("%M"),
        "{second}":  date.strftime("%S"),
        "{counter}": pad,
        "{index}":   str(index).zfill(4),
    }
    result = template
    for token, value in replacements.items():
        result = result.replace(token, value)
    # Remove characters that are unsafe in filenames
    result = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", result)
    return result.strip()


def _safe_dest(dest: Path) -> Path:
    """Append (1), (2), … to dest if a file with that name already exists."""
    if not dest.exists():
        return dest
    stem, suffix, parent = dest.stem, dest.suffix, dest.parent
    counter = 1
    while True:
        candidate = parent / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def bulk_rename(
    source: Path,
    pattern: str,
    recursive: bool,
    prefer_exif: bool,
    start_counter: int,
    counter_pad: int,
    filter_ext: list[str] | None,
    dry_run: bool,
    log: Callable[[str], None],
) -> list[dict]:
    """Rename all files in source according to the pattern template."""
    results = []

    glob_pattern = "**/*" if recursive else "*"
    files = sorted(f for f in source.glob(glob_pattern) if f.is_file())

    if filter_ext:
        exts = {e.lower().lstrip(".") for e in filter_ext}
        files = [f for f in files if f.suffix.lower().lstrip(".") in exts]

    for i, file in enumerate(files, start=start_counter):
        date = get_file_date(file, prefer_exif=prefer_exif)
        new_stem = _build_name(pattern, file, i, date, counter_pad)
        new_name = new_stem + file.suffix.lower()
        dest = _safe_dest(file.parent / new_name)

        results.append({"src": file, "dest": dest, "action": "rename"})
        log(f"  {'[DRY RUN] ' if dry_run else ''}RENAME  {file.name}  →  {dest.name}")

        if not dry_run and file != dest:
            file.rename(dest)

    return results
