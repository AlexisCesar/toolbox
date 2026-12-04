import asyncio

from textual.widgets import Static

from src.tui import ToolboxTUI
from src.utils.config import config
from src.utils.themes import RETRO_THEME
from src.views.home import Home, RETRO_LOGO_ASCII_ART
from src.views.settings import theme_options


def test_retro_theme_uses_ascii_art_and_symbol_navigation(monkeypatch) -> None:
    monkeypatch.setitem(config._data["ui"], "theme", RETRO_THEME)

    async def check_theme() -> None:
        app = ToolboxTUI()
        async with app.run_test(size=(160, 45)):
            assert app.theme == RETRO_THEME
            assert app.has_class("retro-theme")
            assert RETRO_THEME in theme_options()

            logo = str(app.query_one("#ascii-art", Static).content)
            for line in RETRO_LOGO_ASCII_ART.splitlines():
                assert line in logo

            captions = app._sidebar_captions(RETRO_THEME)
            assert captions[:12] == [
                "> Home",
                "$ Bash",
                "[ ] TODO list",
                "# Calendar",
                "[.] Scripts",
                "[=] Logs",
                "[!] Health Checkers",
                "[+] Notes",
                "[*] Markdown Preview",
                "[>] My Projects",
                "[%] Utilities",
                "[+] Addons",
            ]
            assert all(
                caption.isascii()
                for caption in [*captions[:12], *captions[-2:]]
            )

    asyncio.run(check_theme())


def test_retro_home_guidance_replaces_the_bug_emoji() -> None:
    instructions = Home().instructions(RETRO_THEME)

    assert "\U0001F41E" not in instructions
    assert "- * Found an issue" in instructions
