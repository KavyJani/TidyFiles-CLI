from pathlib import Path
import click
from .organizer import organize_directory, undo_last_run


@click.group()
def main():
    """TidyFiles: Organize messy folders, detect duplicates, and undo safely."""


@main.command()
@click.argument(
    "path",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=Path.home() / "Downloads",
)
@click.option(
    "--no-date",
    is_flag=True,
    help="Group only by file category without YYYY-MM subfolders.",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Preview what would be moved without changing any files.",
)
def organize(path: Path, no_date: bool, dry_run: bool):
    """Sort files in PATH by type/date and isolate exact duplicates."""
    stats = organize_directory(path, by_date=not no_date, dry_run=dry_run)
    prefix = "[DRY RUN] " if dry_run else ""
    click.echo(
        f"{prefix}Done in {path}:\n"
        f"  • Organized: {stats['moved']}\n"
        f"  • Duplicates isolated: {stats['duplicates']}\n"
        f"  • Skipped: {stats['skipped']}"
    )


@main.command()
@click.argument(
    "path",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=Path.home() / "Downloads",
)
def undo(path: Path):
    """Undo the most recent organize run in PATH."""
    stats = undo_last_run(path)
    if stats["restored"] == 0 and stats["missing"] == 0:
        click.echo(f"No undo history found in {path}.")
        return
    click.echo(
        f"Undo complete in {path}:\n"
        f"  • Restored: {stats['restored']}\n"
        f"  • Missing: {stats['missing']}"
    )


if __name__ == "__main__":
    main()
