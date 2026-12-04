import asyncio

from textual.widgets import ContentSwitcher

from src.tui import ToolboxTUI


def test_views_are_mounted_only_when_selected() -> None:
    app = ToolboxTUI()

    async def check_lazy_loading() -> None:
        async with app.run_test(size=(120, 40)) as pilot:
            switcher = app.query_one("#main-content-switcher", ContentSwitcher)
            assert [child.id for child in switcher.children] == ["home-view"]

            app.action_select_view(8)
            for _ in range(20):
                if switcher.current == "markdow-preview-view":
                    break
                await pilot.pause(0.05)

            assert switcher.current == "markdow-preview-view"
            assert [child.id for child in switcher.children] == [
                "home-view",
                "markdow-preview-view",
            ]

    asyncio.run(check_lazy_loading())
