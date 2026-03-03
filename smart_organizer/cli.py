"""CLI entry point for smart-file-organizer (command: sfo)."""

import sys
from pathlib import Path

import click

from . import __version__
from .organizer import organize_by_type, organize_by_date
from .renamer import bulk_rename


def _log(msg: str) -> None:
    click.echo(msg)


def _summary(results: list[dict], dry_run: bool) -> None:
    total = len(results)
    label = "Would process" if dry_run else "Processed"
    click.echo(f"\n{label} {total} file{'s' if total != 1 else ''}.")
    if dry_run:
        click.echo("Run without --dry-run to apply changes.")


# ─── Root group ───────────────────────────────────────────────────────────────

@click.group()
@click.version_option(__version__, prog_name="sfo")
def cli():
    """Smart File Organizer — bulk rename and sort files by type, date, or metadata.

    \b
    Examples:
      sfo organize ~/Downloads --by-type
      sfo organize ~/Photos --by-date --date-format "%Y/%m" --use-exif
      sfo rename ~/Downloads --pattern "{year}-{month}-{day}_{name}"
      sfo rename ~/Photos --pattern "{date}_{counter}" --use-exif --dry-run
    """


# ─── organize ─────────────────────────────────────────────────────────────────

@cli.command()
@click.argument("source", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--by-type",  "mode", flag_value="type",  default=True,
              help="Sort files into type folders (Images, Videos, Documents, …).")
@click.option("--by-date",  "mode", flag_value="date",
              help="Sort files into date folders (e.g. 2024/03).")
@click.option("--dest", "-d", type=click.Path(file_okay=False, path_type=Path),
              default=None,
              help="Destination root. Defaults to SOURCE.")
@click.option("--date-format", default="%Y/%m", show_default=True,
              help="strftime format for date folders (used with --by-date).")
@click.option("--use-exif/--no-exif", default=True, show_default=True,
              help="Prefer EXIF date over file-modified date for images.")
@click.option("--recursive/--no-recursive", "-r", default=False,
              help="Also process files in subdirectories.")
@click.option("--dry-run", is_flag=True,
              help="Preview changes without moving any files.")
def organize(source, mode, dest, date_format, use_exif, recursive, dry_run):
    """Organize files in SOURCE into subfolders by type or date."""
    if dry_run:
        click.echo("[DRY RUN] No files will be moved.\n")

    if mode == "type":
        click.echo(f"Organizing by type: {source}")
        results = organize_by_type(source, dest, recursive, dry_run, _log)
    else:
        click.echo(f"Organizing by date ({date_format}): {source}")
        results = organize_by_date(
            source, dest, date_format, recursive, use_exif, dry_run, _log
        )

    _summary(results, dry_run)


# ─── rename ───────────────────────────────────────────────────────────────────

@cli.command()
@click.argument("source", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--pattern", "-p", required=True,
              help=(
                  "Naming template. Tokens: {name} {ext} {date} {year} {month} "
                  "{day} {hour} {minute} {second} {counter}"
              ))
@click.option("--use-exif/--no-exif", default=True, show_default=True,
              help="Prefer EXIF date over file-modified date for images.")
@click.option("--start-counter", default=1, show_default=True,
              help="Starting number for the {counter} token.")
@click.option("--counter-pad", default=3, show_default=True,
              help="Zero-pad width for {counter} (e.g. 3 → 001).")
@click.option("--ext", "-e", "filter_ext", multiple=True,
              help="Only rename files with this extension (repeatable, e.g. -e jpg -e png).")
@click.option("--recursive/--no-recursive", "-r", default=False,
              help="Also rename files in subdirectories.")
@click.option("--dry-run", is_flag=True,
              help="Preview renames without changing any files.")
def rename(source, pattern, use_exif, start_counter, counter_pad, filter_ext, recursive, dry_run):
    """Bulk rename files in SOURCE using a pattern template.

    \b
    Available tokens:
      {name}     original filename (no extension)
      {ext}      file extension (no dot)
      {date}     YYYY-MM-DD
      {year}     4-digit year
      {month}    2-digit month
      {day}      2-digit day
      {hour}     hour (24h)
      {minute}   minute
      {second}   second
      {counter}  zero-padded counter (see --counter-pad)
    """
    if dry_run:
        click.echo("[DRY RUN] No files will be renamed.\n")

    click.echo(f"Renaming files in: {source}")
    click.echo(f"Pattern: {pattern}\n")

    results = bulk_rename(
        source=source,
        pattern=pattern,
        recursive=recursive,
        prefer_exif=use_exif,
        start_counter=start_counter,
        counter_pad=counter_pad,
        filter_ext=list(filter_ext) if filter_ext else None,
        dry_run=dry_run,
        log=_log,
    )

    _summary(results, dry_run)


# ─── clean ────────────────────────────────────────────────────────────────────

@cli.command()
@click.argument("source", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--dry-run", is_flag=True,
              help="Preview which empty folders would be removed.")
def clean(source, dry_run):
    """Remove empty folders inside SOURCE."""
    if dry_run:
        click.echo("[DRY RUN] No folders will be deleted.\n")

    removed = 0
    # Walk bottom-up so nested empty dirs are caught
    for folder in sorted(source.rglob("*"), reverse=True):
        if folder.is_dir() and folder != source:
            if not any(folder.iterdir()):
                click.echo(f"  {'[DRY RUN] ' if dry_run else ''}REMOVE  {folder.relative_to(source)}/")
                if not dry_run:
                    folder.rmdir()
                removed += 1

    label = "Would remove" if dry_run else "Removed"
    click.echo(f"\n{label} {removed} empty folder{'s' if removed != 1 else ''}.")


def main():
    cli()


if __name__ == "__main__":
    main()
