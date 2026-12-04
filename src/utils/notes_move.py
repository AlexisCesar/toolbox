"""Filesystem operations for moving Notes files and folders."""

import os
import shutil
from pathlib import Path


def move_notes_item(
    source: str | Path,
    destination_directory: str | Path,
    notes_root: str | Path,
) -> Path:
    """Move a Notes item into a folder inside the configured Notes root.

    The configured root is immutable. Moves into the source folder, outside the
    Notes root, or onto an existing item are rejected before touching the disk.
    """
    root = Path(notes_root).resolve(strict=True)
    source_path = Path(source).absolute()
    source_resolved = source_path.resolve(strict=True)
    destination = Path(destination_directory).resolve(strict=True)

    if source_resolved == root:
        raise ValueError("The Notes root folder cannot be moved.")
    if not _is_within(source_resolved, root):
        raise ValueError("The selected item is outside the Notes folder.")
    if not destination.is_dir():
        raise NotADirectoryError(f"The destination is not a folder: {destination}")
    if not _is_within(destination, root):
        raise ValueError("Choose a destination inside the Notes folder.")
    if source_resolved.is_dir() and _is_within(destination, source_resolved):
        raise ValueError("A folder cannot be moved into itself or one of its subfolders.")

    target = destination / source_path.name
    if target == source_path:
        raise ValueError("The item is already in that folder.")
    if os.path.lexists(target):
        raise FileExistsError(f"An item named '{source_path.name}' already exists there.")

    shutil.move(str(source_path), str(target))
    return target


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
    except ValueError:
        return False
    return True
