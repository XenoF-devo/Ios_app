import flet as ft
from core.i18n import TEXTS
from views.settings_view import THEMES


def build_add_meal_dialog(page: ft.Page, products_db: dict, eaten_history: dict, state: dict, on_sync, open_prod_dlg):
    keys = list(products_db.keys())
    m_state = {"meal": "breakfast", "selected": keys[0] if keys else None}

    title_txt = ft.Text(size=20, weight=ft.FontWeight.BOLD)
    search_tf = ft.TextField(prefix_icon=ft.Icons.SEARCH, height=42, content_padding=10, text_size=14, border_radius=12, border_color="transparent")
    prod_list_col = ft.Column(spacing=6, scroll=ft.ScrollMode.AUTO, height=185)

    grams_tf = ft.TextField(
        value="150", keyboard_type=ft.KeyboardType.NUMBER, input_filter=ft.NumbersOnlyInputFilter(),
        width=90, height=44, content_padding=10, border_radius=12, border_color="transparent",
    )
    preview_txt = ft.Text(size=12, weight=ft.FontWeight.W_600, color=ft.Colors.BLUE_500)
    preview_box = ft.Container(padding=8, border_radius=10, alignment=ft.Alignment.CENTER, content=preview_txt)

    add_btn = ft.FilledButton(icon=ft.Icons.ADD, expand=True, height=44)
    own_btn = ft.TextButton(icon=ft.Icons.ADD_CIRCLE_OUTLINE)
    close_btn = ft.TextButton(on_click=lambda e: page.pop_dialog())

    def update_preview():
        t = TEXTS[state["lang"]]
        name = m_state["selected"]
        g = float(grams_tf.value) if grams_tf.value else 0
        if name in products_db and g > 0:
            d, f = products_db[name], g / 100.0
            preview_txt.value = f"{int(g)}{t['g']} → {d[0]*f:.0f} {t['kcal']} • {t['p']}:{d[1]*f:.1f} {t['f']}:{d[2]*f:.1f} {t['c']}:{d[3]*f:.1f}"
        else:
            preview_txt.value = ""

    def select_product(name: str):
        m_state["selected"] = name
        refresh_list()
        page.update()

    def refresh_list(e=None):
        t = TEXTS[state["lang"]]
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        field_bg = "#262A30" if cfg["dark"] else "#F5F6FA"
        border_col = "#2C3038" if cfg["dark"] else "#E9ECEF"

        q = (search_tf.value or "").strip().lower()
        filtered = [k for k in products_db.keys() if q in k.lower()]
        if m_state["selected"] not in filtered:
            m_state["selected"] = filtered[0] if filtered else None

        prod_list_col.controls.clear()
        for name in filtered:
            d = products_db[name]
            is_sel = (name == m_state["selected"])
            photo = d[4] if len(d) > 4 else None

            leading = ft.Image(src=photo, width=36, height=36, fit=ft.BoxFit.COVER, border_radius=8) if photo else ft.Container(
                width=36, height=36, bgcolor=border_col, border_radius=8, alignment=ft.Alignment.CENTER,
                content=ft.Icon(ft.Icons.RESTAURANT, size=18, color=cfg["sub"]),
            )
            sel_bg = "#1D2B44" if cfg["dark"] else "#EEF4FF"
            card = ft.Container(
                bgcolor=sel_bg if is_sel else field_bg,
                border=ft.Border.all(1.5, ft.Colors.BLUE_500) if is_sel else ft.Border.all(1, border_col),
                border_radius=12, padding=8, on_click=lambda e, n=name: select_product(n),
                content=ft.Row(spacing=8, controls=[
                    leading,
                    ft.Column(spacing=1, expand=True, controls=[
                        ft.Text(name, size=13, weight=ft.FontWeight.BOLD, color=cfg["text"], max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(f"{d[0]:.0f} {t['kcal']} • {t['p']}:{d[1]} {t['f']}:{d[2]} {t['c']}:{d[3]}", size=11, color=cfg["sub"]),
                    ]),
                    ft.IconButton(icon=ft.Icons.EDIT, icon_size=16, icon_color=ft.Colors.BLUE_400, on_click=lambda e, n=name: open_prod_dlg(n)),
                    ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, icon_size=16, icon_color=ft.Colors.RED_400, on_click=lambda e, n=name: (products_db.pop(n, None), refresh_list(), on_sync())),
                ]),
            )
            prod_list_col.controls.append(card)
        update_preview()

    search_tf.on_change = lambda e: (refresh_list(), page.update())
    grams_tf.on_change = lambda e: (update_preview(), page.update())

    def set_quick_grams(val: int):
        grams_tf.value = str(val)
        update_preview()
        page.update()

    quick_chips = ft.Row(spacing=6, alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
        ft.OutlinedButton(f"{g}г", height=30, on_click=lambda e, v=g: set_quick_grams(v)) for g in (50, 100, 150, 200)
    ])

    def confirm_add(e):
        name = m_state["selected"]
        if name in products_db and grams_tf.value and float(grams_tf.value) > 0:
            grams = float(grams_tf.value)
            d, f = products_db[name], grams / 100.0
            eaten_history.setdefault(state["date"].isoformat(), []).append({
                "meal": m_state["meal"], "name": name, "grams": int(grams),
                "photo": d[4] if len(d) > 4 else None,
                "k": d[0]*f, "p": d[1]*f, "f": d[2]*f, "c": d[3]*f,
            })
            page.pop_dialog()
            on_sync()

    add_btn.on_click = confirm_add
    own_btn.on_click = lambda e: open_prod_dlg()

    dialog = ft.AlertDialog(
        shape=ft.RoundedRectangleBorder(radius=22),
        title=ft.Row([title_txt, own_btn], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        content=ft.Column(tight=True, width=320, spacing=10, controls=[
            search_tf, prod_list_col, quick_chips, preview_box, ft.Row([grams_tf, add_btn], spacing=8),
        ]),
        actions=[close_btn],
    )

    def open_for_meal(meal_key: str, display_title: str = None):
        t = TEXTS[state["lang"]]
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        field_bg = "#262A30" if cfg["dark"] else "#F5F6FA"

        dialog.bgcolor = cfg["card"]
        title_txt.value = display_title or t.get(f"meal_{meal_key}", meal_key)
        title_txt.color = cfg["text"]
        search_tf.bgcolor = grams_tf.bgcolor = field_bg
        preview_box.bgcolor = "#1D2B44" if cfg["dark"] else "#F0F5FF"
        add_btn.style = ft.ButtonStyle(bgcolor="#F5F6FA" if cfg["dark"] else "#1A1D1F", color="#121417" if cfg["dark"] else "#FFFFFF")

        m_state["meal"] = meal_key
        search_tf.hint_text, grams_tf.label = t["search_prod"], t["grams"]
        add_btn.content, own_btn.content, close_btn.content = t["add_meal"], t["own_prod"], t["cancel"]
        refresh_list()
        page.show_dialog(dialog)

    return open_for_meal, refresh_list
