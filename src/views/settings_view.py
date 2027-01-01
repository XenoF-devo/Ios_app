import flet as ft
from core.i18n import TEXTS


THEMES = {
    "light": {"name_ru": "Светлая", "name_en": "Light", "bg": "#F5F6FA", "card": "#FFFFFF", "text": "#1A1D1F", "sub": "#6F767E", "dark": False},
    "cream": {"name_ru": "Крем", "name_en": "Cream", "bg": "#FFF6EB", "card": "#FFFFFF", "text": "#2B2118", "sub": "#7D6B5D", "dark": False},
    "mint": {"name_ru": "Мята", "name_en": "Mint", "bg": "#ECF9F5", "card": "#FFFFFF", "text": "#132A24", "sub": "#58756D", "dark": False},
    "sky": {"name_ru": "Небо", "name_en": "Sky", "bg": "#EDF4FF", "card": "#FFFFFF", "text": "#14213D", "sub": "#5C6B89", "dark": False},
    "dark": {"name_ru": "Тёмная", "name_en": "Dark", "bg": "#121417", "card": "#1E2126", "text": "#F5F6FA", "sub": "#9BA1A6", "dark": True},
}

IPHONE_SIZES = [
    ("Full HD 1080p (по умолчанию)", 390, 760),
    ("iPhone X / XS / 11 Pro", 375, 812),
    ("iPhone XR / 11 / XS Max", 414, 896),
    ("iPhone 12 / 13 / 14", 390, 844),
    ("iPhone 12–14 Pro Max", 428, 926),
    ("iPhone 15 / 16 / 16 Pro", 393, 852),
    ("iPhone 16 Pro Max", 440, 956),
    ("iPhone 17 / 18 Pro", 402, 874),
    ("iPhone 17 / 18 Pro Max", 440, 956),
]

def build_settings_view(page: ft.Page, state: dict, on_theme_changed, on_lang_changed):
    dev_state = {"device": "Full HD 1080p (по умолчанию)"}

    title_txt = ft.Text(size=26, weight=ft.FontWeight.BOLD)
    sub_txt = ft.Text(size=13)
    lang_lbl = ft.Text(size=14, weight=ft.FontWeight.BOLD)
    theme_lbl = ft.Text(size=14, weight=ft.FontWeight.BOLD)
    bg_lbl = ft.Text(size=14, weight=ft.FontWeight.BOLD)
    dev_lbl = ft.Text(size=14, weight=ft.FontWeight.BOLD)
    resize_lbl = ft.Text(size=13, weight=ft.FontWeight.W_500)

    def toggle_resizable(e):
        val = e.control.value
        page.window.resizable = val
        page.window.maximizable = val
        page.update()

    resize_switch = ft.Switch(value=False, on_change=toggle_resizable)

    lang_dd = ft.Dropdown(
        value=state["lang"], border_color="transparent", content_padding=ft.Padding.symmetric(horizontal=10, vertical=4), expand=True,
        options=[ft.dropdown.Option("ru", "Русский"), ft.dropdown.Option("en", "English")],
    )
    lang_dd.on_select = lambda e: on_lang_changed(lang_dd.value)
    lang_box = ft.Container(border_radius=12, content=ft.Row([lang_dd]))

    swatches_row = ft.Row(spacing=8, wrap=True)
    devices_col = ft.Column(spacing=6)

    def select_device(name: str, w: int, h: int):
        dev_state["device"] = name
        page.window.width = w
        page.window.height = h
        rebuild_devices()
        page.update()

    def rebuild_devices():
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        outline = "#4B5563" if cfg["dark"] else "#CBD5E1"
        devices_col.controls.clear()
        for name, w, h in IPHONE_SIZES:
            act = (dev_state["device"] == name)
            devices_col.controls.append(
                ft.Container(
                    bgcolor=("#1D2B44" if cfg["dark"] else "#EEF4FF") if act else ("#262A30" if cfg["dark"] else "#F8F9FA"),
                    padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                    border_radius=12,
                    border=ft.Border.all(1.8, ft.Colors.BLUE_500) if act else ft.Border.all(1, outline),
                    on_click=lambda e, n=name, ww=w, hh=h: select_device(n, ww, hh),
                    content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                        ft.Text(name, size=13, weight=ft.FontWeight.BOLD if act else ft.FontWeight.W_500, color=cfg["text"]),
                        ft.Text(f"{w}×{h}", size=12, color=cfg["sub"]),
                    ]),
                )
            )

    def rebuild_swatches():
        swatches_row.controls.clear()
        is_ru = (state["lang"] == "ru")
        for key, cfg in THEMES.items():
            active = (state["theme"] == key)
            swatches_row.controls.append(
                ft.Container(
                    bgcolor=cfg["bg"],
                    padding=ft.Padding.symmetric(horizontal=14, vertical=9),
                    border_radius=14,
                    border=ft.Border.all(2.5, ft.Colors.BLUE_500) if active else ft.Border.all(1, "#94A3B8"),
                    on_click=lambda e, k=key: (state.update({"theme": k}), on_theme_changed()),
                    content=ft.Text(cfg["name_ru"] if is_ru else cfg["name_en"], size=13, weight=ft.FontWeight.BOLD, color=cfg["text"]),
                )
            )

    bg_picker = ft.FilePicker()
    page.services.append(bg_picker)

    async def pick_bg_image(e):
        files = await bg_picker.pick_files(dialog_title="Выберите фон", allow_multiple=False, file_type=ft.FilePickerFileType.IMAGE)
        if files and len(files) > 0:
            state["bg_image"] = files[0].path
            on_theme_changed()

    pick_bg_btn = ft.FilledButton(icon=ft.Icons.WALLPAPER, height=42, on_click=pick_bg_image)
    clear_bg_btn = ft.OutlinedButton(icon=ft.Icons.DELETE_OUTLINE, height=42, on_click=lambda e: (state.update({"bg_image": None}), on_theme_changed()))

    lang_card = ft.Container(padding=16, border_radius=18, content=ft.Column([lang_lbl, lang_box], spacing=8))
    theme_card = ft.Container(padding=16, border_radius=18, content=ft.Column([
        theme_lbl, swatches_row, ft.Divider(height=12), bg_lbl, ft.Row([pick_bg_btn, clear_bg_btn], spacing=8),
    ], spacing=10))
    dev_card = ft.Container(padding=16, border_radius=18, visible=not page.web and page.platform != ft.PagePlatform.IOS, content=ft.Column([
        dev_lbl,
        ft.Row([resize_lbl, resize_switch], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        devices_col,
    ], spacing=8))

    def apply_settings_style():
        t = TEXTS[state["lang"]]
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        card_bg = cfg["card"] + "E6" if state.get("bg_image") else cfg["card"]
        border_col = "#2C3038" if cfg["dark"] else "#E9ECEF"
        outline_col = "#4B5563" if cfg["dark"] else "#CBD5E1"

        title_txt.value, title_txt.color = t["tab_settings"], cfg["text"]
        sub_txt.value, sub_txt.color = t["settings_title"], cfg["sub"]
        lang_lbl.value, lang_lbl.color = t["lang_label"], cfg["text"]
        theme_lbl.value, theme_lbl.color = ("Цвет темы" if state["lang"] == "ru" else "Theme Color"), cfg["text"]
        bg_lbl.value, bg_lbl.color = ("Фоновая картинка" if state["lang"] == "ru" else "Wallpaper"), cfg["text"]
        dev_lbl.value, dev_lbl.color = ("Тест экрана iPhone (для ПК)" if state["lang"] == "ru" else "iPhone Screen Test (PC)"), cfg["text"]
        resize_lbl.value, resize_lbl.color = ("Растягивать окно мышкой" if state["lang"] == "ru" else "Allow window resizing"), cfg["text"]

        lang_box.bgcolor, lang_box.border = ("#262A30" if cfg["dark"] else "#F8F9FA"), ft.Border.all(1.2, outline_col)
        pick_bg_btn.style = ft.ButtonStyle(bgcolor="#F5F6FA" if cfg["dark"] else "#1A1D1F", color="#121417" if cfg["dark"] else "#FFFFFF")
        pick_bg_btn.content = "Выбрать фото" if state["lang"] == "ru" else "Choose photo"
        clear_bg_btn.content = "Сбросить" if state["lang"] == "ru" else "Reset"
        clear_bg_btn.visible = bool(state.get("bg_image"))

        for c in (lang_card, theme_card, dev_card):
            c.bgcolor, c.border = card_bg, ft.Border.all(1, border_col)
        rebuild_swatches()
        rebuild_devices()

    view = ft.Column(expand=True, spacing=12, scroll=ft.ScrollMode.AUTO, controls=[
        ft.Column([title_txt, sub_txt], spacing=2), lang_card, theme_card, dev_card,
    ])
    return view, apply_settings_style
