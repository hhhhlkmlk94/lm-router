"""Settings: appearance, gateway."""

import flet as ft

from components.section_header import section_header
from components.settings_kit import setting_row, settings_card
from core import theme, tokens
from core.logging import LOG
from core.notify import show_snack
from core.settings import AppSettings
from core.state import AppStateCtx
from state.controller_ctx import ControllerMethodsCtx


@ft.component
def SettingsScreen():
    state = ft.use_context(AppStateCtx)
    methods = ft.use_context(ControllerMethodsCtx)
    settings, set_settings = ft.use_state(lambda: AppSettings.load())

    def _reload_settings() -> None:
        fresh = AppSettings.load()
        set_settings(fresh)
        set_port_text(str(fresh.gateway_port))
        set_autostart(fresh.gateway_autostart)

    ft.use_effect(
        _reload_settings,
        [state.settings_version],
    )
    page = getattr(ft.context, "page", None)
    narrow = bool(page and getattr(page, "width", None) and page.width < 600)

    port_text, set_port_text = ft.use_state(str(settings.gateway_port))
    autostart, set_autostart = ft.use_state(settings.gateway_autostart)

    def _section(title: str, rows: list) -> list[ft.Control]:
        return [
            section_header(title),
            settings_card(rows),
        ]

    def _pad(control: ft.Control) -> ft.Container:
        return ft.Container(
            padding=ft.Padding(tokens.SPACE_LG, tokens.SPACE_MD, tokens.SPACE_LG, tokens.SPACE_MD),
            content=control,
        )

    def _theme_card(mode: str, label: str, icon: str) -> ft.Container:
        current = state.theme_mode or "system"
        selected = mode == current

        def _select(e: ft.ControlEvent) -> None:
            if not selected:
                methods.set_theme(mode)

        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(
                        icon,
                        color=theme.PRIMARY if selected else ft.Colors.ON_SURFACE_VARIANT,
                        size=tokens.ICON_SM,
                    ),
                    ft.Text(
                        label,
                        size=tokens.FONT_SM,
                        weight=(ft.FontWeight.W_600 if selected else ft.FontWeight.NORMAL),
                        color=theme.PRIMARY if selected else ft.Colors.ON_SURFACE,
                        font_family=theme.FONT,
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=tokens.SPACE_TIGHT,
            ),
            padding=ft.Padding(
                tokens.SPACE_SM,
                tokens.SPACE_SM,
                tokens.SPACE_SM,
                tokens.SPACE_SM,
            ),
            border_radius=tokens.RADIUS_SM,
            border=ft.Border.all(
                1.5 if selected else 1,
                theme.PRIMARY
                if selected
                else ft.Colors.with_opacity(tokens.OPACITY_MEDIUM, ft.Colors.ON_SURFACE),
            ),
            bgcolor=(
                ft.Colors.with_opacity(tokens.OPACITY_TINT, theme.PRIMARY)
                if selected
                else ft.Colors.TRANSPARENT
            ),
            expand=True,
            ink=True,
            on_click=_select,
            animate=ft.Animation(tokens.ANIM_FAST, "easeOut"),
        )

    def _set_autostart(value: bool) -> None:
        set_autostart(value)
        methods.save_settings({"gateway_autostart": value})

    def _save_gateway(_: object) -> None:
        try:
            port = int(port_text)
            if not 1 <= port <= 65535:
                raise ValueError
        except ValueError:
            show_snack(page, "端口号必须在 1 到 65535 之间。")
            return
        methods.save_settings({"gateway_port": port})
        show_snack(page, "已保存，重启网关后将使用新端口。")

    appearance = _section(
        "外观",
        [
            ft.Container(
                padding=ft.Padding(
                    tokens.SPACE_LG,
                    tokens.SPACE_MD,
                    tokens.SPACE_LG,
                    tokens.SPACE_MD,
                ),
                content=ft.Column(
                    spacing=tokens.SPACE_MD,
                    controls=[
                        ft.Row(
                            spacing=tokens.SPACE_MD,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Container(
                                    content=ft.Icon(
                                        ft.Icons.COLOR_LENS_ROUNDED,
                                        size=tokens.ICON_MD,
                                        color=ft.Colors.ON_SURFACE_VARIANT,
                                    ),
                                    width=tokens.ICON_BACKDROP,
                                    height=tokens.ICON_BACKDROP,
                                    border_radius=tokens.ICON_BACKDROP_RADIUS,
                                    bgcolor=ft.Colors.with_opacity(
                                        tokens.OPACITY_LIGHT,
                                        ft.Colors.ON_SURFACE,
                                    ),
                                    alignment=ft.Alignment.CENTER,
                                ),
                                ft.Column(
                                    spacing=tokens.SPACE_XXS,
                                    expand=True,
                                    controls=[
                                        ft.Text(
                                            "应用主题",
                                            size=tokens.FONT_MD,
                                            weight=ft.FontWeight.W_500,
                                        ),
                                        ft.Text(
                                            "选择浅色、深色或跟随系统",
                                            size=tokens.FONT_XS,
                                            color=ft.Colors.with_opacity(
                                                tokens.OPACITY_DIM,
                                                ft.Colors.ON_SURFACE,
                                            ),
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        ft.Row(
                            controls=[
                                _theme_card("light", "浅色", ft.Icons.LIGHT_MODE_ROUNDED),
                                _theme_card("dark", "深色", ft.Icons.DARK_MODE_ROUNDED),
                                _theme_card(
                                    "system",
                                    "跟随系统",
                                    ft.Icons.SETTINGS_SYSTEM_DAYDREAM_ROUNDED,
                                ),
                            ],
                            spacing=tokens.SPACE_SM,
                        ),
                    ],
                ),
            ),
        ],
    )

    gateway = _section(
        "网关",
        [
            setting_row(
                icon=ft.Icons.ROUTER_ROUNDED,
                title="端口",
                subtitle="本地网关监听的端口号",
                trailing=ft.TextField(
                    value=port_text,
                    label="端口",
                    width=120,
                    text_size=tokens.FONT_SM,
                    keyboard_type=ft.KeyboardType.NUMBER,
                    on_change=lambda e: set_port_text(str(e.control.value or "")),
                ),
                stacked=narrow,
            ),
            setting_row(
                icon=ft.Icons.PLAY_CIRCLE_ROUNDED,
                title="随应用启动",
                subtitle="打开应用时自动启动本地网关",
                trailing=ft.Switch(
                    value=autostart,
                    active_color=ft.Colors.PRIMARY,
                    on_change=lambda e: _set_autostart(bool(e.control.value)),
                ),
                stacked=narrow,
            ),
            ft.Container(
                padding=ft.Padding(
                    left=tokens.SPACE_LG,
                    right=tokens.SPACE_LG,
                    bottom=tokens.SPACE_MD,
                ),
                content=ft.Row(
                    spacing=tokens.SPACE_SM,
                    controls=[
                        ft.FilledButton("保存网关配置", on_click=_save_gateway),
                        ft.OutlinedButton(
                            "刷新模型",
                            icon=ft.Icons.REFRESH,
                            on_click=lambda _: methods.refresh_models(),
                        ),
                    ],
                ),
            ),
        ],
    )

    extra_controls: list[ft.Control] = []
    if page is not None:
        try:
            if page.platform.is_desktop():
                extra_controls.append(
                    _pad(
                        ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            controls=[
                                ft.TextButton("退出", on_click=lambda _: methods.quit_app()),
                            ],
                        ),
                    ),
                )
        except Exception as exc:
            LOG.debug("platform probe failed: %s", exc)

    return ft.ListView(
        expand=True,
        spacing=0,
        controls=[
            ft.Container(height=tokens.SPACE_SM),
            *appearance,
            *gateway,
            *extra_controls,
            ft.Container(height=tokens.SPACE_XXXL),
        ],
    )
