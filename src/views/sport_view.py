from datetime import date, timedelta
import flet as ft
from core.i18n import TEXTS
from views.settings_view import THEMES
from views.body_part import build_body_part
from views.guide_list_part import build_guide_list_part
from dialogs.sport_dialogs import build_exercise_dialog
from dialogs.exercise_guide_dialog import build_guide_dialog

def build_sport_view(page: ft.Page, workouts_history: dict, body_history: dict, state: dict, on_sync):
    sp_state = {"tab": "workouts"}

    title_txt = ft.Text(size=28, weight=ft.FontWeight.BOLD)
    date_sub = ft.Text(size=13)
    cal_btn = ft.IconButton(icon=ft.Icons.CALENDAR_MONTH)
    prev_btn = ft.IconButton(icon=ft.Icons.CHEVRON_LEFT, icon_size=20, on_click=lambda e: (state.update({"date": max(date(2026,1,1), state["date"]-timedelta(days=1))}), on_sync()))
    next_btn = ft.IconButton(icon=ft.Icons.CHEVRON_RIGHT, icon_size=20, on_click=lambda e: (state.update({"date": state["date"]+timedelta(days=1)}), on_sync()))

    seg_w = ft.Container(expand=True, padding=8, border_radius=12, alignment=ft.Alignment.CENTER, content=ft.Text(size=12, weight=ft.FontWeight.BOLD))
    seg_g = ft.Container(expand=True, padding=8, border_radius=12, alignment=ft.Alignment.CENTER, content=ft.Text(size=12, weight=ft.FontWeight.BOLD))
    seg_b = ft.Container(expand=True, padding=8, border_radius=12, alignment=ft.Alignment.CENTER, content=ft.Text(size=12, weight=ft.FontWeight.BOLD))
    seg_box = ft.Container(padding=4, border_radius=16, content=ft.Row([seg_w, seg_g, seg_b], spacing=4))

    for seg, tab_name in ((seg_w, "workouts"), (seg_g, "guide"), (seg_b, "body")):
        seg.on_click = lambda e, tn=tab_name: (sp_state.update({"tab": tn}), update_sport(), page.update())

    open_ex_dlg = build_exercise_dialog(page, workouts_history, state, on_sync)
    open_guide_dlg = build_guide_dialog(page, state, lambda name: open_ex_dlg(None, name), lambda: update_guide_list())
    guide_col, update_guide_list = build_guide_list_part(page, state, open_guide_dlg)
    body_card, update_body = build_body_part(body_history, state, on_sync)

    sec_title = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    add_ex_txt = ft.Text(size=13, weight=ft.FontWeight.BOLD)
    add_ex_ic = ft.Icon(ft.Icons.ADD, size=16)
    add_ex_btn = ft.Container(padding=ft.Padding.symmetric(horizontal=12, vertical=6), border_radius=20, on_click=lambda e: open_ex_dlg(), content=ft.Row([add_ex_ic, add_ex_txt], spacing=4))

    copy_prev_btn = ft.OutlinedButton(icon=ft.Icons.HISTORY_ROUNDED, height=38, on_click=lambda e: (workouts_history.update({state["date"].isoformat(): [dict(x) for x in workouts_history[sorted([k for k, v in workouts_history.items() if k < state["date"].isoformat() and v])[-1]]]}), on_sync()) if any(k < state["date"].isoformat() and v for k, v in workouts_history.items()) else None)

    summary_card = ft.Container(padding=16, border_radius=18)
    ex_list_col = ft.Column(spacing=10)
    empty_card = ft.Container(padding=16, border_radius=16, alignment=ft.Alignment.CENTER)
    workouts_box = ft.Column(spacing=12, controls=[summary_card, ft.Row([sec_title, add_ex_btn], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), empty_card, ex_list_col])

    def update_sport():
        t, d, is_ru = TEXTS[state["lang"]], state["date"], (state["lang"] == "ru")
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        txt_col, sub_col = cfg["text"], cfg["sub"]
        card_bg = cfg["card"] + "E6" if state.get("bg_image") else cfg["card"]
        border_col = "#2C3038" if cfg["dark"] else "#E9ECEF"
        btn_bg, btn_fg = ("#F5F6FA", "#121417") if cfg["dark"] else ("#1A1D1F", "#FFFFFF")

        title_txt.value, title_txt.color = t["tab_sport"], txt_col
        date_sub.value, date_sub.color = f"{t['week_lbl']} {d.isocalendar()[1]} • {d.strftime('%d.%m.%Y')}", sub_col
        cal_btn.icon_color, prev_btn.icon_color, next_btn.icon_color = txt_col, sub_col, sub_col
        seg_box.bgcolor, seg_box.border = card_bg, ft.Border.all(1, border_col)

        for seg, key, lbl in ((seg_w, "workouts", t["sport_workouts"]), (seg_g, "guide", "Техника" if is_ru else "Guide"), (seg_b, "body", t["sport_body"])):
            act = (sp_state["tab"] == key)
            seg.bgcolor = btn_bg if act else "transparent"
            seg.content.value, seg.content.color = lbl, (btn_fg if act else sub_col)

        workouts_box.visible = (sp_state["tab"] == "workouts")
        guide_col.visible = (sp_state["tab"] == "guide")
        body_card.visible = (sp_state["tab"] == "body")

        day_key = d.isoformat()
        items = workouts_history.get(day_key, [])
        tot_kcal = sum(x.get("kcal", 0) for x in items)
        tot_ton = sum(x.get("weight", 0) * x.get("sets", 1) * x.get("reps", 1) for x in items)

        summary_card.bgcolor, summary_card.border = card_bg, ft.Border.all(1, border_col)
        summary_card.content = ft.Row(alignment=ft.MainAxisAlignment.SPACE_AROUND, controls=[
            ft.Row(spacing=10, controls=[
                ft.Stack(width=50, height=50, controls=[ft.ProgressRing(value=min(tot_kcal / 500, 1.0), width=50, height=50, stroke_width=5, color=ft.Colors.ORANGE_500, bgcolor=border_col), ft.Container(width=50, height=50, alignment=ft.Alignment.CENTER, content=ft.Icon(ft.Icons.LOCAL_FIRE_DEPARTMENT_ROUNDED, size=22, color=ft.Colors.ORANGE_500))]),
                ft.Column([ft.Text(f"{tot_kcal} {t['kcal']}", size=16, weight=ft.FontWeight.BOLD, color=txt_col), ft.Text(t["burned_lbl"], size=12, color=sub_col)], spacing=1),
            ]),
            ft.Row(spacing=10, controls=[
                ft.Stack(width=50, height=50, controls=[ft.ProgressRing(value=min(tot_ton / 5000, 1.0), width=50, height=50, stroke_width=5, color=ft.Colors.BLUE_500, bgcolor=border_col), ft.Container(width=50, height=50, alignment=ft.Alignment.CENTER, content=ft.Icon(ft.Icons.FITNESS_CENTER_ROUNDED, size=20, color=ft.Colors.BLUE_500))]),
                ft.Column([ft.Text(f"{tot_ton:.0f} {t['kg']}", size=16, weight=ft.FontWeight.BOLD, color=txt_col), ft.Text(t["tonnage_lbl"], size=12, color=sub_col)], spacing=1),
            ]),
        ])

        sec_title.value, sec_title.color = ("Упражнения" if is_ru else "Exercises"), txt_col
        add_ex_btn.bgcolor, add_ex_ic.color, add_ex_txt.color = btn_bg, btn_fg, btn_fg
        add_ex_txt.value = "Упражнение" if is_ru else "Exercise"
        copy_prev_btn.content = "Повторить прошлую тренировку" if is_ru else "Repeat last workout"
        copy_prev_btn.visible = any(k < day_key and v for k, v in workouts_history.items())

        empty_card.bgcolor, empty_card.border, empty_card.visible = card_bg, ft.Border.all(1, border_col), (len(items) == 0)
        empty_card.content = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8, controls=[ft.Text(t["no_workouts"], size=13, color=sub_col, text_align=ft.TextAlign.CENTER), copy_prev_btn])

        ex_list_col.controls.clear()
        for idx, ex in enumerate(items):
            vol = ex["weight"] * ex["sets"] * ex["reps"]
            ex_list_col.controls.append(ft.Container(
                bgcolor=card_bg, padding=12, border_radius=16, border=ft.Border.all(1, border_col),
                content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                    ft.Row(spacing=10, expand=True, controls=[
                        ft.Container(width=40, height=40, border_radius=12, bgcolor="#1D2B44" if cfg["dark"] else "#EEF4FF", alignment=ft.Alignment.CENTER, content=ft.Icon(ft.Icons.FITNESS_CENTER_ROUNDED, size=19, color=ft.Colors.BLUE_500)),
                        ft.Column(spacing=2, expand=True, controls=[
                            ft.Text(ex["name"], size=14, weight=ft.FontWeight.BOLD, color=txt_col, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                            ft.Text(f"{ex['weight']} {t['kg']} × {ex['sets']}×{ex['reps']} ({vol:.0f} {t['kg']}) • 🔥 {ex['kcal']} {t['kcal']}", size=11, color=sub_col),
                        ]),
                    ]),
                    ft.Row(spacing=0, controls=[
                        ft.IconButton(icon=ft.Icons.HELP_OUTLINE_ROUNDED, icon_size=18, icon_color=sub_col, on_click=lambda e, n=ex["name"]: open_guide_dlg(n)),
                        ft.IconButton(icon=ft.Icons.EDIT_OUTLINED, icon_size=18, icon_color=ft.Colors.BLUE_400, on_click=lambda e, i=idx: open_ex_dlg(i)),
                        ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, icon_size=18, icon_color=ft.Colors.RED_400, on_click=lambda e, i=idx: (items.pop(i), on_sync())),
                    ]),
                ]),
            ))
        update_guide_list()
        update_body()

    header = ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Column(spacing=0, controls=[ft.Row(spacing=0, controls=[title_txt, prev_btn, next_btn]), date_sub]), cal_btn])
    return ft.Column(expand=True, spacing=12, scroll=ft.ScrollMode.AUTO, controls=[header, seg_box, workouts_box, guide_col, body_card]), cal_btn, update_sport
