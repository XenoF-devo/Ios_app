import time
import flet as ft
from core.i18n import TEXTS
from views.settings_view import THEMES


MEAL_ICONS = [
    ("sun", ft.Icons.WB_SUNNY_ROUNDED, ft.Colors.BLUE_500),
    ("soup", ft.Icons.SOUP_KITCHEN_ROUNDED, ft.Colors.PURPLE_400),
    ("sunset", ft.Icons.WB_TWILIGHT_ROUNDED, ft.Colors.AMBER_500),
    ("apple", ft.Icons.ECO_ROUNDED, ft.Colors.TEAL_500),
    ("coffee", ft.Icons.LOCAL_CAFE_ROUNDED, ft.Colors.CYAN_500),
    ("dinner", ft.Icons.RESTAURANT_ROUNDED, ft.Colors.INDIGO_400),
    ("sport", ft.Icons.FITNESS_CENTER_ROUNDED, ft.Colors.ORANGE_500),
    ("bolt", ft.Icons.BOLT_ROUNDED, ft.Colors.PINK_400),
]
ICON_LOOKUP = {k: (ic, col) for k, ic, col in MEAL_ICONS}

def get_default_meals(lang: str = "ru") -> list:
    is_ru = (lang == "ru")
    return [
        {"key": "breakfast", "name": "Завтрак" if is_ru else "Breakfast", "icon": "sun", "share": 0.25},
        {"key": "lunch", "name": "Обед" if is_ru else "Lunch", "icon": "soup", "share": 0.35},
        {"key": "dinner", "name": "Ужин" if is_ru else "Dinner", "icon": "sunset", "share": 0.30},
        {"key": "snack", "name": "Перекус" if is_ru else "Snack", "icon": "apple", "share": 0.10},
    ]

def build_meal_section_dialog(page: ft.Page, meals_list: list, state: dict, on_sync):
    m_state = {"icon": "sun", "edit_idx": None}

    title_txt = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    name_tf = ft.TextField(
        border=ft.OutlineInputBorder(border_radius=12),
        content_padding=10,
        text_size=14,
    )
    icons_row = ft.Row(spacing=8, wrap=True, alignment=ft.MainAxisAlignment.CENTER)
    save_btn = ft.FilledButton(height=42)
    cancel_btn = ft.TextButton(on_click=lambda e: page.pop_dialog())

    def rebuild_icons():
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        icons_row.controls.clear()
        for k, ic, col in MEAL_ICONS:
            act = (m_state["icon"] == k)
            icons_row.controls.append(
                ft.Container(
                    width=52, height=52, border_radius=14, alignment=ft.Alignment.CENTER,
                    bgcolor=col if act else ("#262A30" if cfg["dark"] else "#F5F6FA"),
                    border=ft.Border.all(2, cfg["text"]) if act else ft.Border.all(1, "#CBD5E1"),
                    on_click=lambda e, kk=k: (m_state.update({"icon": kk}), rebuild_icons(), page.update()),
                    content=ft.Icon(ic, size=24, color="#FFFFFF" if act else col),
                )
            )

    def save_section(e):
        title = (name_tf.value or "").strip()
        if not title:
            return
        idx = m_state["edit_idx"]
        if idx is not None and 0 <= idx < len(meals_list):
            meals_list[idx]["name"] = title
            meals_list[idx]["icon"] = m_state["icon"]
        else:
            meals_list.append({"key": f"m_{int(time.time())}", "name": title, "icon": m_state["icon"], "share": 0.15})
        page.pop_dialog()
        on_sync()

    save_btn.on_click = save_section
    dialog = ft.AlertDialog(
        shape=ft.RoundedRectangleBorder(radius=22),
        title=title_txt,
        content=ft.Column(tight=True, width=300, spacing=12, controls=[name_tf, icons_row]),
        actions=[cancel_btn, save_btn],
    )

    def open_dialog(edit_idx: int = None):
        is_ru = (state["lang"] == "ru")
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        m_state["edit_idx"] = edit_idx

        dialog.bgcolor = cfg["card"]
        name_tf.bgcolor = "#262A30" if cfg["dark"] else "#F8F9FA"
        name_tf.label = "Название (напр. Полдник)" if is_ru else "Name (e.g. Second Lunch)"

        if edit_idx is not None and 0 <= edit_idx < len(meals_list):
            title_txt.value = "Настроить приём пищи" if is_ru else "Edit Meal Section"
            name_tf.value = meals_list[edit_idx]["name"]
            m_state["icon"] = meals_list[edit_idx].get("icon", "sun")
        else:
            title_txt.value = "Новый приём пищи" if is_ru else "New Meal Section"
            name_tf.value = ""
            m_state["icon"] = "coffee"

        title_txt.color = cfg["text"]
        save_btn.content, cancel_btn.content = TEXTS[state["lang"]]["save"], TEXTS[state["lang"]]["cancel"]
        save_btn.style = ft.ButtonStyle(bgcolor="#F5F6FA" if cfg["dark"] else "#1A1D1F", color="#121417" if cfg["dark"] else "#FFFFFF")
        rebuild_icons()
        page.show_dialog(dialog)

    return open_dialog
