from datetime import date, timedelta
import flet as ft
from core.i18n import TEXTS
from dialogs.rings_widget import build_rings_widget
from views.settings_view import THEMES
from core.meals_config import ICON_LOOKUP, build_meal_section_dialog


def build_diary_view(page: ft.Page, eaten_history: dict, water_history: dict, activity_history: dict, workouts_history: dict, meals_list: list, target_norm: dict, state: dict, on_sync, open_edit_grams, open_act_dlg, open_for_meal):
    day_title = ft.Text("Сегодня", size=28, weight=ft.FontWeight.BOLD)
    week_sub = ft.Text("Неделя 1", size=13)
    steps_chip = ft.Text("0 шагов", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_700)
    summary_lbl = ft.Text("Сводка", size=18, weight=ft.FontWeight.BOLD)
    nutrition_lbl = ft.Text("Питание", size=18, weight=ft.FontWeight.BOLD)

    open_section_dlg = build_meal_section_dialog(page, meals_list, state, on_sync)
    add_sec_txt = ft.Text(size=13, weight=ft.FontWeight.BOLD)
    add_sec_ic = ft.Icon(ft.Icons.ADD, size=16)
    add_section_btn = ft.Container(
        padding=ft.Padding.symmetric(horizontal=12, vertical=6),
        border_radius=20,
        on_click=lambda e: open_section_dlg(),
        content=ft.Row([add_sec_ic, add_sec_txt], spacing=4),
    )

    rings_card, update_rings = build_rings_widget(open_act_dlg)
    meals_col = ft.Column(spacing=10)
    water_text = ft.Text(size=14, weight=ft.FontWeight.W_600)

    cal_btn = ft.IconButton(icon=ft.Icons.CALENDAR_MONTH)
    prev_btn = ft.IconButton(icon=ft.Icons.CHEVRON_LEFT, icon_size=20, on_click=lambda e: (state.update({"date": max(date(2026,1,1), state["date"]-timedelta(days=1))}), on_sync()))
    next_btn = ft.IconButton(icon=ft.Icons.CHEVRON_RIGHT, icon_size=20, on_click=lambda e: (state.update({"date": state["date"]+timedelta(days=1)}), on_sync()))
    water_minus = ft.IconButton(icon=ft.Icons.REMOVE_CIRCLE_OUTLINE, on_click=lambda e: (water_history.update({state["date"].isoformat(): max(0, water_history.get(state["date"].isoformat(), 0) - 250)}), on_sync()))
    water_plus = ft.IconButton(icon=ft.Icons.ADD_CIRCLE_OUTLINE, icon_color=ft.Colors.CYAN_500, on_click=lambda e: (water_history.update({state["date"].isoformat(): water_history.get(state["date"].isoformat(), 0) + 250}), on_sync()))
    water_card = ft.Container(padding=12, border_radius=16, content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[water_text, ft.Row(spacing=0, controls=[water_minus, water_plus])]))

    def update_diary():
        t, d, today = TEXTS[state["lang"]], state["date"], date.today()
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        txt_col, sub_col = cfg["text"], cfg["sub"]
        card_bg = cfg["card"] + "E6" if state.get("bg_image") else cfg["card"]
        border_col = "#2C3038" if cfg["dark"] else "#E9ECEF"
        btn_bg = "#F5F6FA" if cfg["dark"] else "#1A1D1F"
        btn_fg = "#121417" if cfg["dark"] else "#FFFFFF"

        day_title.value, day_title.color = (t["today"] if d == today else (t["yesterday"] if d == today - timedelta(days=1) else d.strftime("%d.%m.%Y"))), txt_col
        week_sub.value, week_sub.color = f"{t['week_lbl']} {d.isocalendar()[1]} • {d.strftime('%d.%m.%Y')}", sub_col
        summary_lbl.value, summary_lbl.color, nutrition_lbl.value, nutrition_lbl.color = t["summary_lbl"], txt_col, t["nutrition_lbl"], txt_col

        add_section_btn.bgcolor = btn_bg
        add_sec_ic.color = add_sec_txt.color = btn_fg
        add_sec_txt.value = "Добавить приём" if state["lang"] == "ru" else "Add Meal"

        cal_btn.icon_color, prev_btn.icon_color, next_btn.icon_color, water_minus.icon_color = txt_col, sub_col, sub_col, sub_col

        day_key = d.isoformat()
        day_act = activity_history.get(day_key, {"steps": 0, "burned": 0})
        burned = day_act.get("burned", 0) + sum(x.get("kcal", 0) for x in workouts_history.get(day_key, []))
        steps_chip.value = f"🔥 {day_act.get('steps', 0)} {t['steps']}"
        water_text.value, water_text.color = f"💧 {t['water']}: {water_history.get(day_key, 0)} / 2000 {t['ml']}", txt_col
        water_card.bgcolor, water_card.border = card_bg, ft.Border.all(1, border_col)

        day_items = eaten_history.get(day_key, [])
        update_rings(sum(x["k"] for x in day_items), sum(x["p"] for x in day_items), sum(x["f"] for x in day_items), sum(x["c"] for x in day_items), burned, target_norm, state)

        total_shares = sum(m.get("share", 0.25) for m in meals_list) or 1.0
        meals_col.controls.clear()

        for m_idx, m in enumerate(meals_list):
            m_key, m_title = m["key"], m["name"]
            ic, col = ICON_LOOKUP.get(m.get("icon", "sun"), (ft.Icons.WB_SUNNY_ROUNDED, ft.Colors.BLUE_500))
            share = m.get("share", 0.25) / total_shares

            m_items = [(i, x) for i, x in enumerate(day_items) if x.get("meal", "breakfast") == m_key]
            m_kcal, m_goal = sum(x["k"] for _, x in m_items), max(1, round((target_norm["kcal"] + burned) * share))

            items_rows = [ft.Row(spacing=4, controls=[
                ft.Image(src=item["photo"], width=24, height=24, fit=ft.BoxFit.COVER, border_radius=6) if item.get("photo") else ft.Container(),
                ft.Text(f"{item['name']} ({item['grams']}{t['g']}) • {item['k']:.0f} {t['kcal']}", size=12, color=sub_col, expand=True),
                ft.IconButton(icon=ft.Icons.EDIT, icon_size=15, icon_color=ft.Colors.BLUE_400, on_click=lambda e, i=idx: open_edit_grams(i)),
                ft.IconButton(icon=ft.Icons.CLOSE, icon_size=15, icon_color=ft.Colors.RED_400, on_click=lambda e, i=idx: (day_items.pop(i), on_sync())),
            ]) for idx, item in m_items]

            icon_badge = ft.Container(
                width=46, height=46, border_radius=23, on_click=lambda e, ii=m_idx: open_section_dlg(ii),
                content=ft.Stack(width=46, height=46, controls=[
                    ft.ProgressRing(value=min(m_kcal / m_goal, 1.0), width=46, height=46, stroke_width=5, color=col, bgcolor=border_col),
                    ft.Container(width=46, height=46, alignment=ft.Alignment.CENTER, content=ft.Icon(ic, size=21, color=col)),
                ]),
            )

            actions_row = ft.Row(spacing=0, controls=[
                ft.IconButton(icon=ft.Icons.EDIT_OUTLINED, icon_size=17, icon_color=sub_col, on_click=lambda e, ii=m_idx: open_section_dlg(ii)),
                ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, icon_size=17, icon_color=sub_col, on_click=lambda e, ii=m_idx: (meals_list.pop(ii), on_sync())),
                ft.IconButton(icon=ft.Icons.ADD, icon_color=btn_fg, bgcolor=btn_bg, on_click=lambda e, mk=m_key, mt=m_title: open_for_meal(mk, mt)),
            ])

            meals_col.controls.append(ft.Container(
                bgcolor=card_bg, padding=12, border_radius=16, border=ft.Border.all(1, border_col),
                content=ft.Column(spacing=6, controls=[
                    ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                        ft.Row(spacing=10, expand=True, controls=[
                            icon_badge,
                            ft.Column(spacing=2, expand=True, controls=[
                                ft.Text(m_title, size=15, weight=ft.FontWeight.BOLD, color=txt_col, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Text(f"{m_kcal:.0f} / {m_goal} {t['kcal']}", size=12, color=sub_col),
                            ]),
                        ]),
                        actions_row,
                    ]),
                    ft.Column(spacing=2, controls=items_rows) if items_rows else ft.Container(),
                ]),
            ))

    header = ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
        ft.Column(spacing=0, controls=[ft.Row(spacing=0, controls=[day_title, prev_btn, next_btn]), week_sub]),
        ft.Row(spacing=4, controls=[ft.Container(bgcolor="#FFF3E0", padding=ft.Padding.symmetric(horizontal=10, vertical=6), border_radius=20, content=steps_chip, on_click=lambda e: open_act_dlg()), cal_btn]),
    ])
    nutr_header = ft.Row([nutrition_lbl, add_section_btn], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
    return ft.Column(expand=True, spacing=12, scroll=ft.ScrollMode.AUTO, controls=[header, summary_lbl, rings_card, nutr_header, meals_col, water_card]), cal_btn, update_diary
