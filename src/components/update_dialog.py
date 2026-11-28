"""Update / release notes dialog (FFmpeg port): GITHUB_WEB markdown body."""

from collections.abc import Callable

import flet as ft

from core import constants, theme, tokens
from core.logging import LOG

_RELEASE_NOTES_FALLBACK = "请前往 GitHub Releases 页面查看更新日志。"


def build_update_dialog(
    page: ft.Page,
    update_data: dict | None = None,
    url_launcher: object | None = None,
    on_close: Callable[[], None] | None = None,
    theme_mode: str = "system",
) -> ft.AlertDialog:
    is_update = update_data is not None
    title = (update_data or {}).get("title") or f"{constants.APP_NAME} {constants.APP_VERSION}"
    notes = (update_data or {}).get("release_notes") or _RELEASE_NOTES_FALLBACK
    is_mandatory = bool((update_data or {}).get("mandatory", False))

    def _launch(url: str) -> None:
        # Flet1: URLs open via the registered UrlLauncher service (async).
        if url_launcher is None:
            LOG.warning("url launcher unavailable; cannot open %s", url)
            return
        page.run_task(url_launcher.launch_url, url)

    def _open_download(_: object) -> None:
        data = update_data or {}
        github_url = data.get("github_url") or constants.GITHUB_RELEASE_URL
        _launch(github_url)

    def _close(_: object) -> None:
        if on_close is not None:
            on_close()
        else:
            page.pop_dialog()

    actions = [
        ft.FilledButton(
            "下载更新" if is_update else "在 GitHub 查看",
            on_click=_open_download,
        ),
    ]
    if not is_mandatory:
        actions.append(ft.TextButton("关闭", on_click=_close))

    return ft.AlertDialog(
        modal=is_mandatory,
        title=ft.Text(title, weight=ft.FontWeight.BOLD),
        content=ft.Container(
            width=tokens.DIALOG_WIDTH_MD,
            height=tokens.DIALOG_HEIGHT_SM,
            content=ft.Column(
                scroll=ft.ScrollMode.AUTO,
                controls=[
                    theme.markdown(
                        notes,
                        is_dark=theme.is_dark_mode(page, theme_mode),
                        on_tap_link=lambda e: _launch(e.data),
                    ),
                ],
            ),
        ),
        actions=actions,
        actions_alignment=ft.MainAxisAlignment.END,
        shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_LG),
    )
