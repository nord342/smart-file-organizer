"""Basic tests for smart-file-organizer."""

import pytest
from pathlib import Path
import tempfile
import shutil

from smart_organizer.metadata import get_file_type_folder
from smart_organizer.organizer import organize_by_type
from smart_organizer.renamer import bulk_rename


@pytest.fixture
def tmp_dir():
    d = tempfile.mkdtemp()
    yield Path(d)
    shutil.rmtree(d)


def _make_files(root: Path, names: list[str]) -> list[Path]:
    files = []
    for name in names:
        f = root / name
        f.write_text("test")
        files.append(f)
    return files


# ── metadata ──────────────────────────────────────────────────────────────────

class TestGetFileTypeFolder:
    def test_image_extensions(self):
        for ext in [".jpg", ".jpeg", ".png", ".gif", ".heic"]:
            assert get_file_type_folder(Path(f"photo{ext}")) == "Images"

    def test_video_extensions(self):
        for ext in [".mp4", ".mov", ".mkv"]:
            assert get_file_type_folder(Path(f"video{ext}")) == "Videos"

    def test_document_extensions(self):
        for ext in [".pdf", ".docx", ".txt", ".md"]:
            assert get_file_type_folder(Path(f"doc{ext}")) == "Documents"

    def test_archive_extensions(self):
        for ext in [".zip", ".tar", ".gz", ".rar"]:
            assert get_file_type_folder(Path(f"archive{ext}")) == "Archives"

    def test_unknown_extension(self):
        assert get_file_type_folder(Path("file.xyz123")) == "Other"

    def test_no_extension(self):
        assert get_file_type_folder(Path("Makefile")) == "Other"


# ── organizer ─────────────────────────────────────────────────────────────────

class TestOrganizeByType:
    def test_dry_run_moves_nothing(self, tmp_dir):
        _make_files(tmp_dir, ["photo.jpg", "document.pdf", "song.mp3"])
        logs = []
        organize_by_type(tmp_dir, None, False, dry_run=True, log=logs.append)
        # Files still in original location
        assert (tmp_dir / "photo.jpg").exists()
        assert (tmp_dir / "document.pdf").exists()
        assert not (tmp_dir / "Images").exists()

    def test_moves_files_to_type_folders(self, tmp_dir):
        _make_files(tmp_dir, ["photo.jpg", "document.pdf", "song.mp3"])
        organize_by_type(tmp_dir, None, False, dry_run=False, log=lambda m: None)
        assert (tmp_dir / "Images" / "photo.jpg").exists()
        assert (tmp_dir / "Documents" / "document.pdf").exists()
        assert (tmp_dir / "Audio" / "song.mp3").exists()

    def test_handles_name_collision(self, tmp_dir):
        _make_files(tmp_dir, ["photo.jpg"])
        (tmp_dir / "Images").mkdir()
        (tmp_dir / "Images" / "photo.jpg").write_text("existing")
        organize_by_type(tmp_dir, None, False, dry_run=False, log=lambda m: None)
        assert (tmp_dir / "Images" / "photo (1).jpg").exists()


# ── renamer ───────────────────────────────────────────────────────────────────

class TestBulkRename:
    def test_dry_run_renames_nothing(self, tmp_dir):
        _make_files(tmp_dir, ["a.jpg", "b.jpg"])
        bulk_rename(tmp_dir, "{year}-{name}", False, True, 1, 3, None, True, lambda m: None)
        assert (tmp_dir / "a.jpg").exists()
        assert (tmp_dir / "b.jpg").exists()

    def test_counter_pattern(self, tmp_dir):
        _make_files(tmp_dir, ["a.txt", "b.txt", "c.txt"])
        bulk_rename(tmp_dir, "file_{counter}", False, False, 1, 3, None, False, lambda m: None)
        assert (tmp_dir / "file_001.txt").exists()
        assert (tmp_dir / "file_002.txt").exists()
        assert (tmp_dir / "file_003.txt").exists()

    def test_ext_filter(self, tmp_dir):
        _make_files(tmp_dir, ["photo.jpg", "doc.pdf", "song.mp3"])
        bulk_rename(tmp_dir, "img_{counter}", False, False, 1, 3, ["jpg"], False, lambda m: None)
        assert (tmp_dir / "img_001.jpg").exists()
        assert (tmp_dir / "doc.pdf").exists()   # untouched
        assert (tmp_dir / "song.mp3").exists()  # untouched
