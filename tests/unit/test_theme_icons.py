from unittest.mock import MagicMock

from textual.widgets import DirectoryTree

from src.utils.themes import RETRO_THEME, theme_icon
from src.views.home import Home, RETRO_LOGO_ASCII_ART
from src.views.notes import Notes, NotesDirectoryTree


def test_theme_icon_uses_symbols_only_for_the_retro_theme() -> None:
    assert theme_icon(RETRO_THEME, "icon", "[+] Add") == "[+] Add"
    assert theme_icon("textual-dark", "icon", "[+] Add") == "icon"
    assert theme_icon(None, "icon", "[+] Add") == "icon"


def test_retro_home_art_and_guidance_use_ascii_symbols() -> None:
    home = Home()

    assert all(character.isascii() for character in RETRO_LOGO_ASCII_ART)
    assert chr(0x1F41E) not in home.instructions(RETRO_THEME)
    assert "Ctrl+G" in home.instructions(RETRO_THEME)
    assert "F2/F3" in home.instructions(RETRO_THEME)
    assert "F4" in home.instructions(RETRO_THEME)


def test_notes_use_ascii_symbols_for_retro_and_restore_standard_tree_icons() -> None:
    tree = MagicMock()
    NotesDirectoryTree.apply_theme(tree, RETRO_THEME)
    assert (tree.ICON_NODE, tree.ICON_NODE_EXPANDED, tree.ICON_FILE) == (
        "[+] ",
        "[-] ",
        "[F] ",
    )

    NotesDirectoryTree.apply_theme(tree, None)
    assert tree.ICON_NODE == DirectoryTree.ICON_NODE
    assert tree.ICON_NODE_EXPANDED == DirectoryTree.ICON_NODE_EXPANDED
    assert tree.ICON_FILE == DirectoryTree.ICON_FILE

    notes = Notes(MagicMock())
    assert notes._button_label("new-note-button", RETRO_THEME) == "[+] New Note"
    assert notes._button_label("delete-button", RETRO_THEME) == "[-] Delete"
