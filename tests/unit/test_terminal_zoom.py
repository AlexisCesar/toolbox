from unittest.mock import Mock

from src.utils.terminal_zoom import MAX_TERMINAL_ZOOM_LEVEL, adjust_terminal_zoom


def test_adjust_terminal_zoom_emits_xterm_font_increase() -> None:
    level, sequence = adjust_terminal_zoom(0, 1)

    assert level == 1
    assert sequence == "\x1b]50;#+1\x07"


def test_adjust_terminal_zoom_emits_decrease_and_reset_deltas() -> None:
    level, sequence = adjust_terminal_zoom(2, -1)
    assert (level, sequence) == (1, "\x1b]50;#-1\x07")

    level, sequence = adjust_terminal_zoom(level, -level)
    assert (level, sequence) == (0, "\x1b]50;#-1\x07")


def test_adjust_terminal_zoom_is_bounded() -> None:
    level, sequence = adjust_terminal_zoom(0, MAX_TERMINAL_ZOOM_LEVEL + 1)
    assert level == MAX_TERMINAL_ZOOM_LEVEL
    assert sequence == f"\x1b]50;#+{MAX_TERMINAL_ZOOM_LEVEL}\x07"

    unchanged_level, unchanged_sequence = adjust_terminal_zoom(level, 1)
    assert unchanged_level == level
    assert unchanged_sequence is None


def test_tui_zoom_actions_send_terminal_control_and_track_relative_level() -> None:
    from src.tui import ToolboxTUI

    app = Mock()
    app._driver = Mock()
    app._terminal_zoom_level = 0

    ToolboxTUI._adjust_terminal_zoom(app, 2)

    app._driver.write.assert_called_once_with("\x1b]50;#+2\x07")
    assert app._terminal_zoom_level == 2
    app.refresh.assert_called_once_with(layout=True)


def test_zoom_reset_returns_to_the_font_size_at_startup() -> None:
    from src.tui import ToolboxTUI

    app = Mock()
    app._terminal_zoom_level = 2
    adjust_zoom = Mock()
    app._adjust_terminal_zoom = adjust_zoom

    ToolboxTUI.action_zoom_reset(app)

    adjust_zoom.assert_called_once_with(-2)
