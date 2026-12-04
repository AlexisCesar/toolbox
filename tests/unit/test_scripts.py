import asyncio
from threading import get_ident
from unittest.mock import Mock

from src.utils.config import Config, iter_script_files
from src.utils.themes import RETRO_THEME
from src.views.scripts import (
    Scripts,
    format_script_display_name,
    format_scripts_directory_label,
    script_type_label,
)


def test_script_files_respect_configured_depth(tmp_path) -> None:
    root_script = tmp_path / "root.py"
    level_one_script = tmp_path / "one" / "nested.sh"
    level_two_script = tmp_path / "one" / "two" / "deep.sql"
    unsupported_file = tmp_path / "one" / "readme.txt"
    batch_script = tmp_path / "run.bat"
    for path in (root_script, level_one_script, level_two_script, unsupported_file, batch_script):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    def relative_paths(depth: int) -> list[str]:
        return sorted(path.relative_to(tmp_path).as_posix() for path in iter_script_files(tmp_path, depth))

    assert relative_paths(0) == ["root.py", "run.bat"]
    assert relative_paths(1) == ["one/nested.sh", "root.py", "run.bat"]
    assert relative_paths(5) == ["one/nested.sh", "one/two/deep.sql", "root.py", "run.bat"]


def test_scripts_depth_defaults_and_clamps_to_supported_range() -> None:
    settings = Config.__new__(Config)
    settings._data = {"scripts": {"timeout": 3}}
    assert settings.scripts_depth == 0

    settings._data["scripts"]["depth"] = 9
    assert settings.scripts_depth == Config.MAX_SCRIPTS_DEPTH

    settings._data["scripts"]["depth"] = -2
    assert settings.scripts_depth == 0


def test_scripts_directory_label_mentions_depth_only_when_enabled(tmp_path) -> None:
    assert format_scripts_directory_label(tmp_path, 0) == f"Reading scripts from: \U0001F4C2 {tmp_path.absolute()}"
    assert format_scripts_directory_label(tmp_path, 3).endswith("(with a depth of 3 subfolders)")


def test_script_display_name_shows_subfolder_depth(tmp_path) -> None:
    root_script = tmp_path / "hello.py"
    nested_script = tmp_path / "one" / "two" / "hello.py"

    assert format_script_display_name(root_script, tmp_path) == "hello.py"
    assert format_script_display_name(nested_script, tmp_path) == "\U0001F4C1 (2) hello.py"


def test_retro_script_labels_use_ascii_symbols(tmp_path) -> None:
    nested_script = tmp_path / "one" / "two" / "hello.py"

    assert format_scripts_directory_label(tmp_path, 2, RETRO_THEME) == (
        f"Reading scripts from: [DIR] {tmp_path.absolute()} "
        "(with a depth of 2 subfolders)"
    )
    assert format_script_display_name(
        nested_script,
        tmp_path,
        RETRO_THEME,
    ) == "[DIR] (2) hello.py"
    assert script_type_label(".py", RETRO_THEME) == "[PY] Python Script"
    assert script_type_label(".sql", RETRO_THEME) == "[SQL] SQL"


def test_scripts_refresh_discovers_files_off_the_ui_thread(monkeypatch) -> None:
    view = Scripts(Mock())
    main_thread = get_ident()
    discovery_threads: list[int] = []
    view._discover_scripts = lambda *_args: (discovery_threads.append(get_ident()) or {}, [])
    view.query_one = Mock(return_value=Mock(value="report"))
    view._populate_list = Mock()

    asyncio.run(view._refresh_scripts(silent=True, selected_script_id=None))

    assert len(discovery_threads) == 1
    assert discovery_threads[0] != main_thread
    view._populate_list.assert_called_once_with("report")
