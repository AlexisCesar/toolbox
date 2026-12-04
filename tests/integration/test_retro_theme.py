import asyncio

from textual.css.query import NoMatches
from textual.widgets import Button, Static

from src.tui import ToolboxTUI
from src.utils.config import config
from src.utils.themes import RETRO_THEME
from src.views.home import Home, LOGO_ASCII_ART
from src.views.settings import theme_options


def test_retro_theme_uses_ascii_art_and_symbol_navigation(monkeypatch) -> None:
    monkeypatch.setitem(config._data["ui"], "theme", RETRO_THEME)

    async def check_theme() -> None:
        app = ToolboxTUI()
        async with app.run_test(size=(160, 45)) as pilot:
            assert app.theme == RETRO_THEME
            assert app.has_class("retro-theme")
            assert RETRO_THEME in theme_options()

            logo = str(app.query_one("#ascii-art", Static).content)
            for line in LOGO_ASCII_ART.splitlines():
                assert line in logo

            button = app.query_one("#home-update", Button)
            button.focus()
            await pilot.pause()
            assert button.styles.border.top[0] == "round"
            assert button.styles.border.top[1].hex.lower() == "#737373"
            assert button.styles.background.hex.lower() == "#111111"

            await pilot.press("ctrl+g")
            button.focus()
            await pilot.pause()
            assert button.styles.border.top[1].hex.lower() == "#d3d3d3"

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


def test_retro_settings_select_has_a_visible_themeable_border(monkeypatch) -> None:
    monkeypatch.setitem(config._data["ui"], "theme", RETRO_THEME)
    app = ToolboxTUI()

    async def check_select() -> None:
        async with app.run_test(size=(160, 45)) as pilot:
            app.action_select_settings()
            for _ in range(100):
                try:
                    select = app.query_one("#settings-theme-select")
                except NoMatches:
                    await pilot.pause(0.05)
                else:
                    break
            else:
                raise AssertionError("Settings view was not mounted in time.")

            current = select.query_one("SelectCurrent")
            assert current.styles.border.top[1].hex.lower() == "#737373"

            apply_button = app.query_one("#settings-theme-apply-button", Button)
            add_button = app.query_one("#settings-services-add", Button)
            assert add_button.styles.background.hex.lower() == "#111111"
            assert add_button.styles.border.top[1].hex.lower() == "#737373"
            assert await pilot.hover(add_button)
            await pilot.pause()
            assert add_button.styles.background.hex.lower() == "#333333"
            assert add_button.styles.border.top[1].hex.lower() == "#a0a0a0"

            assert await pilot.hover(apply_button)
            await pilot.pause()
            assert apply_button.styles.background.hex.lower() == "#333333"
            assert apply_button.styles.border.top[1].hex.lower() == "#a0a0a0"

            select.focus()
            await pilot.pause()
            assert current.styles.border.top[1].hex.lower() == "#737373"

            await pilot.press("ctrl+g")
            select.focus()
            await pilot.pause()
            assert current.styles.border.top[1].hex.lower() == "#d3d3d3"

            await pilot.click(select)
            await pilot.pause()
            assert not app.has_class("keyboard-mode")
            assert current.styles.border.top[1].hex.lower() == "#737373"
            overlay = select.query_one("SelectOverlay")
            assert overlay.styles.border.top[1].hex.lower() == "#737373"

            export_button = app.query_one("#settings-config-export", Button)
            import_button = app.query_one("#settings-config-import", Button)
            assert export_button.content_size.height == 1
            assert import_button.content_size.height == 1

    asyncio.run(check_select())


def test_retro_bash_controls_keep_labels_on_one_line(monkeypatch) -> None:
    monkeypatch.setitem(config._data["ui"], "theme", RETRO_THEME)
    app = ToolboxTUI()

    async def check_bash_controls() -> None:
        async with app.run_test(size=(160, 45)) as pilot:
            app.action_select_view(1)
            for _ in range(100):
                try:
                    start = app.query_one("#bash-start", Button)
                    stop = app.query_one("#bash-stop", Button)
                except NoMatches:
                    await pilot.pause(0.05)
                else:
                    break
            else:
                raise AssertionError("Bash view was not mounted in time.")

            await pilot.pause()
            assert start.content_size.height == 1
            assert stop.content_size.height == 1

    asyncio.run(check_bash_controls())


def test_retro_home_guidance_replaces_the_bug_emoji() -> None:
    instructions = Home().instructions(RETRO_THEME)

    assert "\U0001F41E" not in instructions
    assert "- * Found an issue" in instructions
