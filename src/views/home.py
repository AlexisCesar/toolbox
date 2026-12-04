from rich.markup import escape
from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, VerticalScroll
from textual.message import Message
from textual.widgets import Button, Rule, Select, Static

from src.utils.seasonal_theme import (
    CHRISTMAS_THEME,
    HALLOWEEN_THEME,
    is_christmas_season,
    is_halloween_season,
    is_theme_available,
)
from src.utils.themes import NETRUNNER_THEME, RETRO_THEME
from src.utils.config import config
from src.version import APP_VERSION, CHANGELOG, VersionChanges


LOGO_ASCII_ART = """[bold #ff5f00]
         ___
  ______//_\\\\______
 /                 \\
|________ _ ________|
 |       |_|       |
 |                 |
 |                 |
 |_________________| [/bold #ff5f00]"""

RETRO_LOGO_ASCII_ART = """      .++..++.
      ||    ||
:#++*##########*++#:
:#+######TT######+#:
:W@@@@@@@||@@@@@@@W:
:W@@@@@@@@@@@@@@@@W:
:##################:"""

INSTRUCTIONS = """[bold]Select an option from the sidebar to get started.[/bold]

First time using the Toolbox? Configure your directories, log folders, health checks, theme and more on the [bold #5f5fff]Settings[/bold #5f5fff] tab.

[bold]Tips:[/bold]

- Use menu letter shortcuts, [bold]Ctrl+G[/bold] to focus the menu, [bold]F2/F3[/bold] to zoom in/out, and [bold]F4[/bold] to reset zoom.

- Need to copy something from the screen such as logs? Hold down the [bold #5f5fff]SHIFT[/bold #5f5fff] key to select text from anywhere on the screen.

- Generating a [u]scripts configuration file[/u] through the [bold #5f5fff]Settings[/bold #5f5fff] tab enable script parameter history. Trust me, it's very helpful!

- Click your level and title in the top-left corner to choose a title you have unlocked.

- \U0001F41E Found an issue or have a feature request? Please submit it on our [link="https://github.com/AlexisCesar/toolbox/issues"]GitHub repository[/link].
"""

CHANGELOG_SECTIONS = (
    ("added", "Added"),
    ("changed", "Changed"),
    ("fixed", "Fixed"),
)


def changelog_versions(
    changelog: dict[str, VersionChanges] = CHANGELOG,
) -> list[str]:
    """Return changelog versions from newest to oldest."""
    return sorted(
        changelog,
        key=lambda version: tuple(int(part) for part in version.split(".")),
        reverse=True,
    )


def format_changelog(
    version: str = APP_VERSION,
    changelog: dict[str, VersionChanges] = CHANGELOG,
) -> str:
    """Format the selected release notes for Rich markup on the Home screen."""
    changes = changelog.get(version, {})
    sections: list[str] = []
    for key, title in CHANGELOG_SECTIONS:
        entries = changes.get(key, [])
        if entries:
            bullets = "\n".join(f"- {escape(entry)}" for entry in entries)
            sections.append(f"[bold]{title}:[/bold]\n{bullets}")

    return f"[bold]Version {escape(version)} Log:[/bold]" + (
        "\n\n" + "\n\n".join(sections) if sections else ""
    )


class Home(Static):
    """A simple home view for the Toolbox TUI."""

    class UpdateRequested(Message):
        """Request that the application open its update workflow."""

    def instructions(self, theme_name: str | None = None) -> str:
        """Return the home guidance with seasonal information when available."""
        seasonal_tips = []
        if is_halloween_season():
            seasonal_tips.append(
                (
                    "- * The Halloween theme is available in Settings from October 1 through November 10."
                    if theme_name == RETRO_THEME
                    else "- \U0001F383 The Halloween theme is available in Settings from October 1 through November 10."
                )
            )
        if is_christmas_season():
            seasonal_tips.append(
                (
                    "- * The Christmas theme is available in Settings throughout December."
                    if theme_name == RETRO_THEME
                    else "- \U0001F384 The Christmas theme is available in Settings throughout December."
                )
            )
        instructions = INSTRUCTIONS
        if seasonal_tips:
            instructions = instructions.replace(
                "[bold]Tips:[/bold]",
                "[bold]Tips:[/bold]\n\n" + "\n\n".join(seasonal_tips),
                1,
            )
        if theme_name == NETRUNNER_THEME:
            instructions = instructions.replace("#5f5fff", "#ff3b5c")
        elif theme_name == RETRO_THEME:
            instructions = instructions.replace("#5f5fff", "#d3d3d3")
            instructions = instructions.replace("- \U0001F41E", "- *")
        return instructions

    def logo_art(self, theme_name: str | None) -> str:
        """Add seasonal greetings directly after the toolbox base."""
        if theme_name == RETRO_THEME:
            return f"[bold #d3d3d3]{RETRO_LOGO_ASCII_ART}[/bold #d3d3d3]"
        if theme_name == HALLOWEEN_THEME:
            return LOGO_ASCII_ART.replace(
                "|_________________| [/bold #ff5f00]",
                "|_________________|[/bold #ff5f00] [#888888]"
                "\U0001F9DB Witching you a spooktacular Halloween![/#888888]",
            )
        if theme_name == CHRISTMAS_THEME:
            return LOGO_ASCII_ART.replace(
                "[bold #ff5f00]", "[bold #f8fafc]", 1
            ).replace(
                "|_________________| [/bold #ff5f00]",
                "|_________________|[/bold #f8fafc] [#d1fae5]"
                "\U0001F381 Wishing you a Merry Christmas![/#d1fae5]",
            )
        if theme_name == NETRUNNER_THEME:
            return LOGO_ASCII_ART.replace("#ff5f00", "#ff1744")
        return LOGO_ASCII_ART

    def apply_theme(self, theme_name: str | None) -> None:
        """Refresh the Home artwork and guidance when the theme changes."""
        self.query_one("#ascii-art", Static).update(self.logo_art(theme_name))
        self.query_one("#home-instructions", Static).update(
            self.instructions(theme_name)
        )

    def compose(self) -> ComposeResult:
        """Create the layout for the home view."""
        theme_name = config.theme if is_theme_available(config.theme) else None
        with Horizontal(id="home-columns"):
            with VerticalScroll(id="home-guidance"):
                yield Static(self.logo_art(theme_name), id="ascii-art")
                yield Rule(line_style="dashed")
                yield Static(self.instructions(theme_name), id="home-instructions")
            with VerticalScroll(id="home-update-log"):
                yield Static("", id="home-update-notice")
                yield Button("Update Toolbox", variant="primary", id="home-update")
                yield Select.from_values(
                    changelog_versions(),
                    prompt="Version",
                    value=APP_VERSION,
                    allow_blank=False,
                    id="home-version-select",
                )
                yield Static(format_changelog(), id="home-changelog")

    def show_update_notice(self, version: str) -> None:
        """Show the update action when a newer release is available."""
        notice = self.query_one("#home-update-notice", Static)
        notice.update(
            f"[bold yellow]New release v{escape(version)} is available. "
            "Use the button below to update this installation.[/bold yellow]"
        )
        notice.display = True
        self.query_one("#home-update", Button).display = True

    @on(Button.Pressed, "#home-update")
    def on_update_pressed(self, event: Button.Pressed) -> None:
        """Ask the app to begin the safe update workflow."""
        event.stop()
        self.post_message(self.UpdateRequested())

    @on(Select.Changed, "#home-version-select")
    def on_changelog_version_changed(self, event: Select.Changed) -> None:
        """Show the release notes for the selected version."""
        if isinstance(event.value, str):
            self.query_one("#home-changelog", Static).update(
                format_changelog(event.value)
            )

    def on_show(self) -> None:
        """Refresh seasonal guidance when returning to the home screen."""
        theme_name = getattr(self.app, "theme", None)
        if not is_theme_available(theme_name):
            theme_name = None
        self.query_one("#home-instructions", Static).update(
            self.instructions(theme_name)
        )
        self.query_one("#ascii-art", Static).update(self.logo_art(theme_name))
