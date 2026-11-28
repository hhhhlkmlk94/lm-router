"""Onboarding: 3 swipeable slides, first slide shows the app icon (SVG)."""

import contextlib

import flet as ft
from flet import Control

from core import theme, tokens
from core.state import AppStateCtx
from state.controller_ctx import ControllerMethodsCtx

_ICON_BACKDROP_RING = 54
_ACTIVE_DOT_WIDTH = tokens.DOT_SIZE * 4
_DOT_HEIGHT = tokens.SPACE_SM
_DOT_RADIUS = 4
_SWIPE_VELOCITY = 200

_SLIDES = [
    {
        "use_app_icon": True,
        "icon": None,
        "color": theme.PRIMARY,
        "title": "本地网关，\n随手可用",
        "body": "直接在手机上运行兼容 OpenAI 接口的本地网关。无需账号、无需 API Key、无需额度。",
    },
    {
        "icon": ft.Icons.DNS_ROUNDED,
        "color": theme.PRIMARY,
        "title": "任意工具，\n任意模型",
        "body": (
            "将 Cursor、Cline、Claude Code 或任意 OpenAI SDK 指向本地网关。"
            "支持一键测试模型、带可选密钥的公网分享及后台保活。"
        ),
    },
    {
        "icon": ft.Icons.PRIVACY_TIP_ROUNDED,
        "color": theme.PRIMARY,
        "title": "数据本地保存，\n安全可控",
        "body": (
            "设置与密钥均保存在本机应用存储中。"
            "请求将直接从你的网络出口发往第三方免费模型提供方。"
        ),
    },
]


def _build_slide(s: dict) -> ft.Column:
    from core.state import state as app_state

    page = getattr(ft.context, "page", None)
    is_dark = theme.is_dark_mode(page, app_state.theme_mode)
    if s.get("use_app_icon"):
        icon_content = ft.Image(
            src="/icon.svg",
            width=tokens.ICON_FEATURE,
            height=tokens.ICON_FEATURE,
            color=ft.Colors.WHITE if is_dark else None,
        )
        bg_color = ft.Colors.with_opacity(
            tokens.OPACITY_TINT,
            ft.Colors.WHITE if is_dark else theme.PRIMARY,
        )
    else:
        icon_content = ft.Icon(s["icon"], size=tokens.ICON_FEATURE, color=s["color"])
        bg_color = ft.Colors.with_opacity(tokens.OPACITY_LIGHT, s["color"])
    return ft.Column(
        [
            ft.Container(
                content=icon_content,
                width=tokens.ICON_FEATURE + _ICON_BACKDROP_RING,
                height=tokens.ICON_FEATURE + _ICON_BACKDROP_RING,
                border_radius=(tokens.ICON_FEATURE + _ICON_BACKDROP_RING) // 2,
                bgcolor=bg_color,
                alignment=ft.Alignment.CENTER,
            ),
            ft.Container(height=tokens.SPACE_XL),
            ft.Text(
                s["title"],
                size=tokens.FONT_XXL,
                weight=ft.FontWeight.W_800,
                text_align=ft.TextAlign.CENTER,
                font_family=theme.FONT,
            ),
            ft.Container(height=tokens.SPACE_MD),
            ft.Text(
                s["body"],
                size=tokens.FONT_MD,
                color=ft.Colors.ON_SURFACE_VARIANT,
                text_align=ft.TextAlign.CENTER,
                font_family=theme.FONT,
            ),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=0,
    )


@ft.component
def OnboardingScreen() -> Control:
    controller = ft.use_context(ControllerMethodsCtx)
    app_state = ft.use_context(AppStateCtx)
    page_idx, set_page_idx = ft.use_state(0)

    is_last = page_idx == len(_SLIDES) - 1

    def _haptic() -> None:
        with contextlib.suppress(Exception):
            page = getattr(ft.context, "page", None)
            svc = None
            if page is not None:
                svc = next(
                    (s for s in getattr(page, "services", []) if isinstance(s, ft.HapticFeedback)),
                    None,
                )
            if svc is None:
                return
            page.run_task(svc.light_impact)

    def _finish() -> None:
        app_state.onboarding_done = True
        app_state.terms_accepted = True
        controller.finish_onboarding()

    def _on_next(e: object = None) -> None:
        _haptic()
        if is_last:
            _finish()
            return
        set_page_idx(page_idx + 1)

    def _on_skip(e: object) -> None:
        _haptic()
        _finish()

    def _on_swipe(e: ft.DragEndEvent) -> None:
        velocity = getattr(e, "primary_velocity", None)
        if velocity is None:
            return
        if velocity < -_SWIPE_VELOCITY and not is_last:
            _haptic()
            set_page_idx(min(page_idx + 1, len(_SLIDES) - 1))
        elif velocity > _SWIPE_VELOCITY and page_idx > 0:
            _haptic()
            set_page_idx(page_idx - 1)

    def _on_dot_click(idx: int) -> None:
        _haptic()
        set_page_idx(idx)

    dots = []
    for i in range(len(_SLIDES)):
        active = i == page_idx
        dot = ft.Container(
            width=_ACTIVE_DOT_WIDTH if active else _DOT_HEIGHT,
            height=_DOT_HEIGHT,
            border_radius=_DOT_RADIUS,
            bgcolor=ft.Colors.PRIMARY
            if active
            else ft.Colors.with_opacity(tokens.OPACITY_LIGHT, ft.Colors.ON_SURFACE),
            animate=ft.Animation(tokens.ANIM_SLOW, "easeOut"),
        )
        dots.append(
            ft.GestureDetector(
                content=dot,
                on_tap=lambda e, idx=i: _on_dot_click(idx),
            ),
        )

    return ft.Container(
        expand=True,
        gradient=ft.LinearGradient(
            begin=ft.Alignment.TOP_CENTER,
            end=ft.Alignment.BOTTOM_CENTER,
            colors=[
                ft.Colors.SURFACE,
                ft.Colors.with_opacity(tokens.OPACITY_FAINT, theme.PRIMARY),
            ],
        ),
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[
                ft.Container(
                    padding=ft.Padding(tokens.SPACE_LG, tokens.SPACE_MD, tokens.SPACE_LG, 0),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.END,
                        controls=[
                            ft.TextButton(
                                "跳过",
                                visible=not is_last,
                                on_click=_on_skip,
                                style=ft.ButtonStyle(color=ft.Colors.ON_SURFACE_VARIANT),
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                    content=ft.GestureDetector(
                        content=ft.Container(
                            content=_build_slide(_SLIDES[page_idx]),
                            alignment=ft.Alignment.CENTER,
                            padding=ft.Padding(tokens.SPACE_XL, 0, tokens.SPACE_XL, 0),
                        ),
                        on_horizontal_drag_end=_on_swipe,
                    ),
                ),
                ft.Container(
                    padding=ft.Padding(tokens.SPACE_LG, 0, tokens.SPACE_LG, tokens.SPACE_LG),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=tokens.SPACE_MD,
                        controls=[
                            ft.Row(
                                controls=dots,
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=tokens.SPACE_SM,
                            ),
                            ft.FilledButton(
                                content=ft.Text(
                                    "开始使用" if is_last else "下一步",
                                    size=tokens.FONT_MD,
                                    weight=ft.FontWeight.W_600,
                                    font_family=theme.FONT,
                                    color=ft.Colors.WHITE,
                                ),
                                icon=ft.Icons.CHECK_ROUNDED
                                if is_last
                                else ft.Icons.ARROW_FORWARD_ROUNDED,
                                on_click=_on_next,
                                width=tokens.CTA_BUTTON_WIDTH,
                                height=tokens.CTA_BUTTON_HEIGHT,
                                style=ft.ButtonStyle(
                                    shape=ft.RoundedRectangleBorder(radius=tokens.RADIUS_XL),
                                ),
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )
