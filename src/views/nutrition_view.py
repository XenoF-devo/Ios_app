import random
import flet as ft
from core.meal_plans_db import PRESET_MENUS, build_scaled_day, get_all_dishes, pick_indices_by_macros
from dialogs.custom_dish_dialog import build_custom_dish_dialog
from views.macro_split_part import build_macro_split_panel
from views.settings_view import THEMES

def build_nutrition_view(page: ft.Page, eaten_history: dict, products_db: dict, meals_list: list, state: dict, on_sync):
    ui = {"mode": "presets", "sex": "M", "goal": "lose", "preset": 0, "custom": list((0, 0, 0, 0)), "meal_kcals": None}
    shares = {"p": list((25, 35, 30, 10)), "f": list((30, 35, 25, 10)), "c": list((30, 40, 20, 10))}

    def _get_weight() -> float:
        try:
            return max(35.0, min(200.0, float(weight_tf.value or 75)))
        except ValueError:
            return 75.0

    def rebuild_from_macros():
        idxs, mkcals = pick_indices_by_macros(shares, ui["goal"], ui["sex"], _get_weight(), products_db)
        ui.update({"mode": "macros", "custom": idxs, "meal_kcals": mkcals})
        update_nutrition()

    split_panel, refresh_split_labels = build_macro_split_panel(state, shares, rebuild_from_macros)

    def on_dish_saved(cat_idx: int, deleted: bool = False):
        pool = get_all_dishes(products_db)
        ui.update({"mode": "custom", "meal_kcals": None})
        ui["custom"][cat_idx] = 0 if deleted else len(pool[cat_idx]) - 1
        on_sync()

    open_custom_dish = build_custom_dish_dialog(page, products_db, on_dish_saved)

    sex_dd = ft.Dropdown(
        value="M", width=142, dense=True,
        options=[ft.dropdown.Option("M", "Мужчина"), ft.dropdown.Option("F", "Женщина")],
        on_select=lambda e: (ui.update({"sex": e.control.value}), rebuild_from_macros() if ui["mode"] == "macros" else update_nutrition()),
    )
    weight_tf = ft.TextField(
        value="75", width=95, dense=True, suffix=ft.Text("кг"),
        keyboard_type=ft.KeyboardType.NUMBER, input_filter=ft.NumbersOnlyInputFilter(),
        on_change=lambda e: rebuild_from_macros() if ui["mode"] == "macros" else update_nutrition(),
    )
    goal_dd = ft.Dropdown(
        value="lose", expand=True, dense=True,
        options=[
            ft.dropdown.Option("lose", "🔥 Похудение"),
            ft.dropdown.Option("maintain", "⚖️ Сохранение мышц"),
            ft.dropdown.Option("gain", "💪 Набор мышц"),
        ],
        on_select=lambda e: (ui.update({"goal": e.control.value}), rebuild_from_macros() if ui["mode"] == "macros" else update_nutrition()),
    )
    preset_dd = ft.Dropdown(
        value="0", expand=True, dense=True,
        options=[ft.dropdown.Option(str(i), m["ru"]) for i, m in enumerate(PRESET_MENUS)],
        on_select=lambda e: (ui.update({"preset": int(e.control.value), "meal_kcals": None}), update_nutrition()),
    )

    mode_row = ft.Row(spacing=4)
    constructor_bar = ft.Row(spacing=6, visible=False, controls=[
        ft.OutlinedButton("🎲 Случайный день", expand=True, on_click=lambda e: (
            ui.update({"custom": [random.randint(0, 50) for _ in range(4)], "meal_kcals": None}), update_nutrition()
        )),
        ft.OutlinedButton("➕ Своё блюдо", on_click=lambda e: open_custom_dish()),
    ])
    summary_txt = ft.Text(size=13, weight=ft.FontWeight.BOLD)
    meals_col = ft.Column(spacing=8)

    def apply_to_diary(e):
        idxs = PRESET_MENUS[ui["preset"]]["idx"] if ui["mode"] == "presets" else ui["custom"]
        items, _ = build_scaled_day(idxs, ui["goal"], ui["sex"], _get_weight(), products_db, state["lang"], ui["meal_kcals"])
        day_key = state["date"].isoformat()
        eaten_history.setdefault(day_key, [])
        for it in items:
            m_key = meals_list[it["meal_idx"]]["key"] if it["meal_idx"] < len(meals_list) else (meals_list[0]["key"] if meals_list else "breakfast")
            eaten_history[day_key].append({**{k: it[k] for k in ("name", "grams", "k", "p", "f", "c")}, "meal": m_key})
        on_sync()
        page.show_dialog(ft.SnackBar(ft.Text("✅ Рацион записан в Дневник!"), open=True))

    add_btn = ft.FilledButton(content=ft.Text("Записать весь день в Дневник"), icon=ft.Icons.ADD_TASK, on_click=apply_to_diary)

    def switch_mode(m: str):
        if m == "macros":
            rebuild_from_macros()
        else:
            ui.update({"mode": m, "meal_kcals": None})
            update_nutrition()

    def update_nutrition():
        cfg = THEMES.get(state["theme"], THEMES["light"])
        preset_dd.visible = ui["mode"] == "presets"
        constructor_bar.visible = ui["mode"] == "custom"
        split_panel.visible = ui["mode"] == "macros"
        refresh_split_labels(ui["goal"], ui["sex"], _get_weight())

        mode_row.controls = [
            ft.FilledButton(
                content=ft.Text(lbl, size=12), expand=True,
                style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_600 if ui["mode"] == m else cfg["card"], color=ft.Colors.WHITE if ui["mode"] == m else cfg["text"]),
                on_click=lambda e, mode=m: switch_mode(mode),
            )
            for m, lbl in (("presets", "📋 10 Меню"), ("custom", "🧩 Конструктор"), ("macros", "🎛 БЖУ приёмов"))
        ]

        pool = get_all_dishes(products_db)
        idxs = PRESET_MENUS[ui["preset"]]["idx"] if ui["mode"] == "presets" else ui["custom"]
        items, totals = build_scaled_day(idxs, ui["goal"], ui["sex"], _get_weight(), products_db, state["lang"], ui["meal_kcals"])
        summary_txt.value = f"📊 Итого: {totals['k']} ккал | Б: {totals['p']}г • Ж: {totals['f']}г • У: {totals['c']}г"
        summary_txt.color = cfg["text"]

        meals_col.controls.clear()
        for m_i, it in enumerate(items):
            m_label = meals_list[m_i]["name"] if m_i < len(meals_list) else ""
            cur_idx = idxs[m_i] % len(pool[m_i])
            raw_dish = pool[m_i][cur_idx]
            is_user_dish = str(raw_dish[0]).startswith("usr_")

            dish_selector = ft.Dropdown(
                value=str(cur_idx), dense=True, expand=True,
                options=[ft.dropdown.Option(str(i), f"{'⭐ ' if str(d[0]).startswith('usr_') else ''}{d[1]}") for i, d in enumerate(pool[m_i])],
                on_select=lambda e, idx=m_i: (
                    ui.update({"mode": "custom", "custom": list(idxs), "meal_kcals": None}),
                    ui["custom"].__setitem__(idx, int(e.control.value)),
                    update_nutrition(),
                ),
            )

            btns = [
                ft.IconButton(
                    icon=ft.Icons.REFRESH, icon_size=18, tooltip="Следующее блюдо",
                    on_click=lambda e, idx=m_i: (
                        ui.update({"mode": "custom", "custom": list(idxs), "meal_kcals": None}),
                        ui["custom"].__setitem__(idx, ui["custom"][idx] + 1),
                        update_nutrition(),
                    ),
                )
            ]
            if is_user_dish:
                btns.insert(0, ft.IconButton(
                    icon=ft.Icons.EDIT, icon_size=18, tooltip="Изменить своё блюдо",
                    on_click=lambda e, dname=raw_dish[1]: open_custom_dish(dname),
                ))

            meals_col.controls.append(ft.Container(
                bgcolor=cfg["card"], border_radius=12, padding=10,
                border=ft.Border.all(1, ft.Colors.with_opacity(0.12, cfg["text"])),
                content=ft.Column(spacing=4, controls=[
                    ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                        ft.Text(f"{m_label} • {it['grams']} г ({round(it['k'])} ккал)", size=12, color=ft.Colors.GREEN_600, weight=ft.FontWeight.BOLD),
                        ft.Row(spacing=0, controls=btns),
                    ]),
                    dish_selector,
                    ft.Text(f"Б: {it['p']}г  |  Ж: {it['f']}г  |  У: {it['c']}г", size=11, color=ft.Colors.GREY_500),
                ]),
            ))

    root = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=8, controls=[
        mode_row, ft.Row(spacing=8, controls=[sex_dd, weight_tf]), goal_dd,
        preset_dd, constructor_bar, split_panel,
        ft.Container(padding=10, border_radius=12, bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.GREEN), content=summary_txt),
        meals_col, add_btn,
    ])
    return root, update_nutrition
