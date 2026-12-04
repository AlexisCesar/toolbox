"""Names for regular application themes."""

NETRUNNER_THEME = "netrunner"
RETRO_THEME = "retro"


def theme_icon(theme_name: str | None, standard: str, retro: str) -> str:
    """Return a text icon that stays readable in the retro terminal theme."""
    return retro if theme_name == RETRO_THEME else standard
