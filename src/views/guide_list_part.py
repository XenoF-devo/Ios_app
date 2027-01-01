import flet as ft
from views.settings_view import THEMES
from core.exercises_db import EXERCISES_GUIDE, MUSCLE_GROUPS, get_exercise_images, download_all_offline_images

def build_guide_list_part(page: ft.Page, state: dict, on_open_guide):
    l_state = {"group": "Все"}

    offline_btn = ft.OutlinedButton(icon=ft.Icons.DOWNLOAD_FOR_OFFLINE_OUTLINED, height=36)
    def run_offline_download(e):
        offline_btn.content = "Сохранение 3D-схем и фото..."
        page.update()
        saved = download_all_offline_images()
        offline_btn.content = f"✅ Всё сохранено оффлайн (+{saved})"
        update_guide_list()
        page.update()

    offline_btn.on_click = run_offline_download

    search_tf = ft.TextField(prefix_icon=ft.Icons.SEARCH, height=40, content_padding=8, text_size=13, border_radius=12, border_color="transparent")
    groups_row = ft.Row(spacing=6, scroll=ft.ScrollMode.AUTO)
    cards_col = ft.Column(spacing=8)
    guide_col = ft.Column(spacing=10, controls=[ft.Row([offline_btn], alignment=ft.MainAxisAlignment.END), search_tf, groups_row, cards_col])

    def update_guide_list():
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        card_bg = cfg["card"] + "E6" if state.get("bg_image") else cfg["card"]
        border_col = "#2C3038" if cfg["dark"] else "#E9ECEF"
        btn_bg, btn_fg = ("#F5F6FA", "#121417") if cfg["dark"] else ("#1A1D1F", "#FFFFFF")

        if not str(offline_btn.content).startswith("✅"):
            offline_btn.content = "Выгрузить всё для оффлайна" if state["lang"] == "ru" else "Save all offline"
        search_tf.hint_text = "Поиск упражнения..." if state["lang"] == "ru" else "Search exercise..."
        search_tf.bgcolor = card_bg

        groups_row.controls.clear()
        for grp in MUSCLE_GROUPS:
            act = (l_state["group"] == grp)
            groups_row.controls.append(ft.Container(
                bgcolor=btn_bg if act else card_bg, padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                border_radius=16, border=ft.Border.all(1, border_col),
                on_click=lambda e, g=grp: (l_state.update({"group": g}), update_guide_list(), page.update()),
                content=ft.Text(grp, size=12, weight=ft.FontWeight.BOLD, color=btn_fg if act else cfg["text"]),
            ))

        q = (search_tf.value or "").strip().lower()
        cards_col.controls.clear()
        for name, info in EXERCISES_GUIDE.items():
            if l_state["group"] != "Все" and info["group"] != l_state["group"]:
                continue
            if q and q not in name.lower() and q not in info["primary"].lower():
                continue
            imgs = get_exercise_images(name)
            thumb = imgs[0] if imgs else ""
            leading = ft.Image(src=thumb, width=48, height=48, fit=ft.BoxFit.COVER, border_radius=10) if thumb else ft.Icon(ft.Icons.FITNESS_CENTER_ROUNDED)
            cards_col.controls.append(ft.Container(
                bgcolor=card_bg, padding=10, border_radius=16, border=ft.Border.all(1, border_col),
                on_click=lambda e, n=name: on_open_guide(n),
                content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                    ft.Row(spacing=10, expand=True, controls=[
                        ft.Container(width=48, height=48, border_radius=10, bgcolor="#FFFFFF", content=leading),
                        ft.Column(spacing=2, expand=True, controls=[
                            ft.Text(name, size=14, weight=ft.FontWeight.BOLD, color=cfg["text"], max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                            ft.Text(f"{info['group']} • {info['primary']}", size=11, color=cfg["sub"], max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                        ]),
                    ]),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, color=cfg["sub"]),
                ]),
            ))

    search_tf.on_change = lambda e: (update_guide_list(), page.update())
    return guide_col, update_guide_list
