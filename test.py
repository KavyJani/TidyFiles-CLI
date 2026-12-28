from pathlib import Path
from tidyfiles.organizer import organize_directory, undo_last_run


def test_organize_and_undo(tmp_path: Path):
    (tmp_path / "Screenshot_2026.png").write_bytes(b"img-bytes-1")
    (tmp_path / "copy_of_screenshot.png").write_bytes(b"img-bytes-1")  # duplicate
    (tmp_path / "resume.pdf").write_bytes(b"pdf-bytes")

    stats = organize_directory(tmp_path, by_date=False)
    assert stats["moved"] == 2
    assert stats["duplicates"] == 1

    assert (tmp_path / "Screenshots" / "Screenshot_2026.png").exists()
    assert (tmp_path / "Duplicates" / "copy_of_screenshot.png").exists()
    assert (tmp_path / "Documents" / "resume.pdf").exists()

    undo_stats = undo_last_run(tmp_path)
    assert undo_stats["restored"] == 3
    assert (tmp_path / "Screenshot_2026.png").exists()
    assert (tmp_path / "copy_of_screenshot.png").exists()
    assert (tmp_path / "resume.pdf").exists()


def test_dry_run_makes_no_changes(tmp_path: Path):
    sample = tmp_path / "notes.txt"
    sample.write_text("hello", encoding="utf-8")

    stats = organize_directory(tmp_path, dry_run=True)
    assert stats["moved"] == 1
    assert sample.exists()
    assert not (tmp_path / "Documents").exists()
