from pathlib import Path

from src.utils.config import Config


def test_vim_motions_preference_defaults_to_disabled(tmp_path: Path) -> None:
    default_path = tmp_path / "config.toml"
    default_path.write_text('[ui]\ntheme = "textual-dark"\n', encoding="utf-8")

    config = Config(default_path, tmp_path / "config.override.toml")

    assert config.vim_motions_enabled is False


def test_vim_motions_preference_persists_without_replacing_other_ui_settings(
    tmp_path: Path,
) -> None:
    default_path = tmp_path / "config.toml"
    default_path.write_text(
        '[ui]\ntheme = "textual-dark"\ntodo_startup_notification = true\n',
        encoding="utf-8",
    )
    override_path = tmp_path / "config.override.toml"
    config = Config(default_path, override_path)

    config.update("ui", "vim_motions_enabled", True)

    assert config.vim_motions_enabled is True
    reloaded = Config(default_path, override_path)
    assert reloaded.vim_motions_enabled is True
    assert reloaded.theme == "textual-dark"
    assert reloaded.todo_startup_notification is True
