from pathlib import Path

import pytest

from src.utils.notes_move import move_notes_item


def test_move_file_preserves_name_and_content(tmp_path: Path) -> None:
    notes_root = tmp_path / "notes"
    destination = notes_root / "archive"
    destination.mkdir(parents=True)
    source = notes_root / "meeting.md"
    source.write_text("notes", encoding="utf-8")

    moved_path = move_notes_item(source, destination, notes_root)

    assert moved_path == destination / source.name
    assert moved_path.read_text(encoding="utf-8") == "notes"
    assert not source.exists()


def test_move_folder_moves_all_nested_content(tmp_path: Path) -> None:
    notes_root = tmp_path / "notes"
    source = notes_root / "old"
    nested_file = source / "nested" / "note.txt"
    nested_file.parent.mkdir(parents=True)
    nested_file.write_text("keep", encoding="utf-8")
    destination = notes_root / "archive"
    destination.mkdir()

    moved_path = move_notes_item(source, destination, notes_root)

    assert (moved_path / "nested" / "note.txt").read_text(encoding="utf-8") == "keep"
    assert not source.exists()


def test_move_rejects_the_notes_root(tmp_path: Path) -> None:
    notes_root = tmp_path / "notes"
    notes_root.mkdir()

    with pytest.raises(ValueError, match="root folder cannot be moved"):
        move_notes_item(notes_root, notes_root, notes_root)


def test_move_rejects_a_destination_outside_the_notes_root(tmp_path: Path) -> None:
    notes_root = tmp_path / "notes"
    notes_root.mkdir()
    source = notes_root / "note.md"
    source.write_text("note", encoding="utf-8")
    outside = tmp_path / "outside"
    outside.mkdir()

    with pytest.raises(ValueError, match="inside the Notes folder"):
        move_notes_item(source, outside, notes_root)


def test_move_rejects_folder_into_itself_or_a_descendant(tmp_path: Path) -> None:
    notes_root = tmp_path / "notes"
    source = notes_root / "folder"
    descendant = source / "child"
    descendant.mkdir(parents=True)

    with pytest.raises(ValueError, match="itself or one of its subfolders"):
        move_notes_item(source, descendant, notes_root)


def test_move_rejects_existing_destination_without_overwriting(tmp_path: Path) -> None:
    notes_root = tmp_path / "notes"
    notes_root.mkdir()
    source = notes_root / "note.md"
    source.write_text("source", encoding="utf-8")
    destination = notes_root / "archive"
    destination.mkdir()
    existing = destination / source.name
    existing.write_text("existing", encoding="utf-8")

    with pytest.raises(FileExistsError, match="already exists"):
        move_notes_item(source, destination, notes_root)

    assert source.read_text(encoding="utf-8") == "source"
    assert existing.read_text(encoding="utf-8") == "existing"


def test_move_rejects_moving_to_the_current_folder(tmp_path: Path) -> None:
    notes_root = tmp_path / "notes"
    notes_root.mkdir()
    source = notes_root / "note.md"
    source.write_text("note", encoding="utf-8")

    with pytest.raises(ValueError, match="already in that folder"):
        move_notes_item(source, notes_root, notes_root)
