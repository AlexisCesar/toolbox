from pathlib import Path
from unittest.mock import Mock

import pytest
from textual.widgets import Button, ListView

from src.tui import ToolboxTUI
from src.views.scripts import ScriptEntry, Scripts
from src.views.todos import Todos


def _binding_actions(bindings: list[tuple[str, str, str]]) -> dict[str, str]:
    return {key: action for key, action, _description in bindings}


def test_menu_shortcuts_use_view_initials_and_can_focus_sidebar() -> None:
    actions = _binding_actions(ToolboxTUI.BINDINGS)

    assert actions["h"] == "select_view(0)"
    assert actions["b"] == "select_view(1)"
    assert actions["t"] == "select_view(2)"
    assert actions["c"] == "select_view(3)"
    assert actions["s"] == "select_view(4)"
    assert actions["k"] == "select_view(6)"
    assert actions["g"] == "select_view(11)"
    assert actions["ctrl+g"] == "focus_sidebar"


def test_focus_sidebar_focuses_the_navigation_list() -> None:
    sidebar = Mock(spec=ListView)
    app = Mock()
    app.query_one.return_value = sidebar

    ToolboxTUI.action_focus_sidebar(app)

    app.query_one.assert_called_once_with("#sidebar-list", ListView)
    sidebar.focus.assert_called_once_with()


def test_todo_view_exposes_common_action_shortcuts() -> None:
    actions = _binding_actions(Todos.BINDINGS)

    assert actions["ctrl+n"] == "add"
    assert actions["ctrl+e"] == "edit"
    assert actions["space"] == "toggle_completed"
    assert actions["delete"] == "delete"
    assert actions["ctrl+p"] == "toggle_paused"


@pytest.mark.parametrize(
    ("script_path", "expected_button"),
    [
        (Path("hello.py"), "#script-run"),
        (Path("query.sql"), "#script-run-sql-server"),
    ],
)
def test_run_shortcut_presses_the_matching_script_action(
    monkeypatch, script_path: Path, expected_button: str
) -> None:
    view = Scripts(Mock())
    view.selected_script = ScriptEntry(
        path=script_path,
        relative_path=script_path.name,
        name=script_path.name,
        script_type="test",
        description="",
    )
    button = Mock(spec=Button)
    query_one = Mock(return_value=button)
    monkeypatch.setattr(view, "query_one", query_one)

    view.action_run_selected()

    query_one.assert_called_once_with(expected_button, Button)
    button.press.assert_called_once_with()


def test_open_shortcut_opens_the_selected_script() -> None:
    view = Scripts(Mock())
    view.selected_script = ScriptEntry(
        path=Path("hello.py"),
        relative_path="hello.py",
        name="hello.py",
        script_type="test",
        description="",
    )
    button = Mock(spec=Button)
    view.query_one = Mock(return_value=button)

    view.action_open_selected()

    view.query_one.assert_called_once_with("#script-open-edit", Button)
    button.press.assert_called_once_with()


def test_script_view_exposes_run_and_open_shortcuts() -> None:
    actions = _binding_actions(Scripts.BINDINGS)

    assert actions["r"] == "run_selected"
    assert actions["o"] == "open_selected"
