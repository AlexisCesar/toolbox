"""Directory picker for moving a Notes item."""

from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, DirectoryTree, Static

from src.utils.config import config
from src.utils.themes import RETRO_THEME


class MoveNoteDialog(ModalScreen[Path | None]):
    """Let the user choose a destination folder within Notes."""

    def __init__(self, notes_root: Path) -> None:
        super().__init__()
        self.notes_root = notes_root
        self.destination_directory = notes_root

    def compose(self) -> ComposeResult:
        with Vertical(id="move-note-dialog"):
            yield Static("Move to folder", id="move-note-title")
            directory_tree = DirectoryTree(self.notes_root, id="move-note-tree")
            if config.theme == RETRO_THEME:
                directory_tree.ICON_NODE = "[+] "
                directory_tree.ICON_NODE_EXPANDED = "[-] "
                directory_tree.ICON_FILE = "[F] "
            yield directory_tree
            yield Static(
                f"Destination: {self.destination_directory}",
                id="move-note-destination",
                markup=False,
            )
            with Horizontal(id="move-note-buttons"):
                yield Button("Move here", variant="success", id="move-note-confirm")
                yield Button("Cancel", id="move-note-cancel")

    def on_directory_tree_directory_selected(
        self, event: DirectoryTree.DirectorySelected
    ) -> None:
        """Update the destination when the user selects a folder in the tree."""
        self.destination_directory = event.path
        self.query_one("#move-note-destination", Static).update(
            f"Destination: {event.path}"
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "move-note-confirm":
            self.dismiss(self.destination_directory)
        elif event.button.id == "move-note-cancel":
            self.dismiss(None)
