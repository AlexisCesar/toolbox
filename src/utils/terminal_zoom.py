"""Helpers for changing font size in terminals that support xterm OSC 50."""


MAX_TERMINAL_ZOOM_LEVEL = 5


def adjust_terminal_zoom(current_level: int, steps: int) -> tuple[int, str | None]:
    """Return the bounded zoom level and an xterm font-menu adjustment.

    The level is relative to the font size in effect when Toolbox starts. OSC 50
    is an xterm extension, so terminals that do not implement font operations
    safely ignore the request.
    """
    next_level = max(
        -MAX_TERMINAL_ZOOM_LEVEL,
        min(MAX_TERMINAL_ZOOM_LEVEL, current_level + steps),
    )
    difference = next_level - current_level
    if difference == 0:
        return current_level, None

    direction = "+" if difference > 0 else "-"
    sequence = f"\x1b]50;#{direction}{abs(difference)}\x07"
    return next_level, sequence
