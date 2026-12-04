"""Application release version and user-facing release notes."""

from typing import TypedDict


class VersionChanges(TypedDict, total=False):
    """Release notes for one application version."""

    date: str
    added: list[str]
    changed: list[str]
    fixed: list[str]


APP_VERSION = "0.7.0"

CHANGELOG: dict[str, VersionChanges] = {
    "0.7.0": {
        "date": "2026-12-04",
        "added": [
            "Bash scrollback paging with Shift+Up/Down and Shift+PageUp/PageDown.",
            "Vim motions for visual selection, character search, bracket matching, line jumps, and redo.",
            "Keyboard shortcuts for view navigation and common TODO and Scripts actions.",
            "Terminal font zoom controls with F2/F3 and F4 reset on terminals that support OSC 50.",
            "Move files and folders within the Notes directory.",
            "Retro monochrome theme with symbol-only controls and consistent button and dropdown borders.",
        ],
        "changed": [
            "Bash sessions start only when New session is selected.",
            "Vim motions preference is shared by Notes and Scripts and saved in user configuration; Notes supports Ctrl+S saving.",
            "Views load on first use and script discovery runs in a background worker to keep the interface responsive.",
            "Keyboard focus highlighting follows keyboard input, and the shared ASCII logo appears in every theme.",
        ],
        "fixed": [
            "Private ANSI graphic-rendition sequences no longer crash the embedded Bash terminal.",
        ],
    },
    "0.6.1": {
        "date": "2026-11-24",
        "fixed": [
            "SQL Server script execution failing due to incorrect query timeout handling.",
        ]
    },
    "0.6.0": {
        "date": "2026-11-18",
        "added": [
            "Structured Addon layouts with panels, tables, styled text, buttons, and toast notifications.",
            "Recommended Addons catalog.",
            "Guarded Toolbox update workflow from the Home screen.",
            "Optional Vim motions in Scripts and Notes, including visual selection and command-line actions.",
            "Console command `uv run toolbox`.",
        ],
        "changed": [
            "Completed TODO items can be hidden without changing saved data or progress.",
            "Log files show modification times and are sorted newest first.",
        ],
    },
    "0.5.0": {
        "date": "2026-11-16",
        "added": [
            "Ability to create a new folder in the Notes view.",
        ],
    },
    "0.4.0": {
        "date": "2026-11-10",
        "added": [
            "Calendar view with iCal subscription.",
            "Version selector to browse release notes.",
            "Export and import configuration.",
            "Run SQL Server scripts directly from the Scripts view.",
            "Addons support.",
            "Check GitHub for newer releases.",
        ],
        "changed": [
            "Added the date and available battery status to the header.",
            "Improved the TODO progress bar by labeling and thickening it.",
            "Show an Admin marker in the header when Toolbox runs with administrator or root privileges.",
            "My Projects now shows one Open action per solution and lets you choose an installed IDE or editor (more editors identified now).",
        ],
        "fixed": [
            "Projects with solution files sometimes would not show the \"Open in Visual Studio\" option.",
        ],
    },
    "0.3.0": {
        "date": "2026-11-07",
        "added": [
            "Change log.",
            "Netrunner theme.",
            "Level and title system.",
            "Ability to create files from the Notes view.",
            "Ability to update script description directly from the Scripts view.",
            "Resource usage and clock.",
        ],
        "changed": [
            "Improved scripts view layout.",
            "Consolidated opening and editing scripts into a single button.",
        ],
    },
}
