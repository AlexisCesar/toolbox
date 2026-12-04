from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import MarkdownViewer, Static

from src.utils.config import config
from src.utils.logger import Logger
from src.utils.themes import theme_icon
from src.views.notes import Notes


class MarkdownPreview(Static):
    """A simple markdown viewer for the Toolbox TUI."""

    def __init__(self, logger: Logger, **kwargs):
        super().__init__(**kwargs)
        self.logger = logger
        self.current_file = None
        self.current_content = ""

    def compose(self) -> ComposeResult:
        """Create the layout for the markdown view."""
        yield Static("-", id="select-file-label")
        with Horizontal(id="markdown-container"):
            yield MarkdownViewer(id="markdown-viewer")

    def load_markdown(self, path: Path | None = None, content: str | None = None) -> None:
        """Load markdown content into the viewer."""
        self.current_file = path.name
        self.run_worker(self._load_markdown(path, content), exclusive=True)

    async def _load_markdown(self, path: Path | None = None, content: str | None = None) -> None:
        markdown_viewer = self.query_one(MarkdownViewer)

        if content is None:
            if path is None:
                content = ""
            else:
                try:
                    content = Notes.read_text_file(path)
                except Exception as error:
                    content = f"Something went wrong while reading the file:\n\n{error}"
                    self.logger.error(content)

        await markdown_viewer.document.update(content)

    def on_show(self) -> None:
        icon = theme_icon(config.theme, chr(0x1F4C3), "[FILE]")
        label_text = f"Viewing file: {icon} {self.current_file}"
        if not self.current_file:
            label_text = f"{icon} No file selected. Open a file from the Notes menu."

        self.query_one("#select-file-label", Static).content = label_text
