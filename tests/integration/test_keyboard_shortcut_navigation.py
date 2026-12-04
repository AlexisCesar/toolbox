import asyncio

from textual.widgets import Button, ListView, OptionList

from src.tui import ToolboxTUI
from src.utils.addon_manager import AddonManager
from src.utils.todo_dialog import TodoEditorDialog
from src.views.bash import Bash
from src.views.scripts import Scripts
from src.views.todos import Todos


def test_navigation_sidebar_and_view_action_shortcuts(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(Bash, "start_session", lambda self: None)
    monkeypatch.setattr(
        "src.tui.AddonManager",
        lambda: AddonManager(tmp_path / "addons"),
    )
    app = ToolboxTUI()

    async def check_shortcuts() -> None:
        async with app.run_test(size=(160, 45)) as pilot:
            switcher = app.query_one("#main-content-switcher")
            sidebar = app.query_one("#sidebar-list", ListView)

            await pilot.press("t")
            assert switcher.current == "todos-view"
            todos = app.query_one("#todos-view", Todos)
            todos.query_one("#todos-table").focus()
            await pilot.press("ctrl+n")
            assert isinstance(app.screen, TodoEditorDialog)
            app.screen.query_one("#todo-editor-cancel", Button).press()
            await pilot.pause()
            assert not isinstance(app.screen, TodoEditorDialog)

            await pilot.press("s")
            await pilot.pause()
            assert switcher.current == "scripts-view"
            scripts = app.query_one("#scripts-view", Scripts)
            run_calls: list[bool] = []
            monkeypatch.setattr(scripts, "action_run_selected", lambda: run_calls.append(True))
            scripts.query_one("#script-list", OptionList).focus()
            await pilot.press("r")
            assert run_calls == [True]

            await pilot.press("ctrl+g")
            assert sidebar.has_focus

    asyncio.run(check_shortcuts())


def test_focus_highlight_tracks_keyboard_and_mouse_input() -> None:
    app = ToolboxTUI()

    async def check_focus_mode() -> None:
        async with app.run_test(size=(120, 40)) as pilot:
            assert not app.has_class("keyboard-mode")

            await pilot.press("ctrl+g")
            assert app.has_class("keyboard-mode")

            await pilot.click("#sidebar-list")
            assert not app.has_class("keyboard-mode")

    asyncio.run(check_focus_mode())
