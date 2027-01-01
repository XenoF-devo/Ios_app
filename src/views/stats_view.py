from datetime import date, datetime, timedelta
import flet as ft
from core.i18n import TEXTS
from core.logic import calc_period_stats
from views.settings_view import THEMES


def build_stats_view(page: ft.Page, eaten_history: dict, water_history: dict, activity_history: dict, target_norm: dict, state: dict):
    s_state = {"mode": "week", "from": date.today() - timedelta(days=6), "to": date.today()}

    title_txt = ft.Text(size=26, weight=ft.FontWeight.BOLD)
    period_lbl = ft.Text(size=13)

    seg_day = ft.Container(expand=True, padding=9, border_radius=12, alignment=ft.Alignment.CENTER, content=ft.Text(size=13, weight=ft.FontWeight.BOLD))
    seg_week = ft.Container(expand=True, padding=9, border_radius=12, alignment=ft.Alignment.CENTER, content=ft.Text(size=13, weight=ft.FontWeight.BOLD))
    seg_cust = ft.Container(expand=True, padding=9, border_radius=12, alignment=ft.Alignment.CENTER, content=ft.Text(size=13, weight=ft.FontWeight.BOLD))
    seg_box = ft.Container(padding=4, border_radius=16, content=ft.Row([seg_day, seg_week, seg_cust], spacing=4))

    from_txt = ft.Text(size=13, weight=ft.FontWeight.W_600)
    to_txt = ft.Text(size=13, weight=ft.FontWeight.W_600)
    from_icon = ft.Icon(ft.Icons.CALENDAR_TODAY, size=16)
    to_icon = ft.Icon(ft.Icons.CALENDAR_TODAY, size=16)

    from_btn = ft.Container(expand=True, padding=10, border_radius=12, content=ft.Row([from_icon, from_txt], alignment=ft.MainAxisAlignment.CENTER, spacing=6))
    to_btn = ft.Container(expand=True, padding=10, border_radius=12, content=ft.Row([to_icon, to_txt], alignment=ft.MainAxisAlignment.CENTER, spacing=6))
    range_row = ft.Row([from_btn, to_btn], spacing=8, visible=False)

    def make_picker(key):
        dp = ft.DatePicker(
            first_date=datetime(2026, 1, 1), last_date=datetime(2036, 12, 31),
            date_picker_mode=ft.DatePickerMode.YEAR,
            on_change=lambda e: (s_state.update({key: e.control.value.date() if isinstance(e.control.value, datetime) else e.control.value}), update_chart(), page.update()) if e.control.value else None,
        )
        page.services.append(dp)
        return dp

    dp_from, dp_to = make_picker("from"), make_picker("to")
    from_btn.on_click = lambda e: page.show_dialog(dp_from)
    to_btn.on_click = lambda e: page.show_dialog(dp_to)

    def set_mode(m):
        s_state["mode"] = m
        update_chart()
        page.update()

    seg_day.on_click = lambda e: set_mode("day")
    seg_week.on_click = lambda e: set_mode("week")
    seg_cust.on_click = lambda e: set_mode("custom")

    summary_card = ft.Container(padding=16, border_radius=18)
    bars_card = ft.Container(padding=14, border_radius=18)
    macros_card = ft.Container(padding=14, border_radius=18)

    def update_chart():
        t = TEXTS[state["lang"]]
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        txt_col, sub_col = cfg["text"], cfg["sub"]
        card_bg = cfg["card"] + "E6" if state.get("bg_image") else cfg["card"]
        border_col = "#2C3038" if cfg["dark"] else "#E9ECEF"
        outline_col = "#4B5563" if cfg["dark"] else "#CBD5E1"

        title_txt.value, title_txt.color = t["tab_stats"], txt_col
        seg_box.bgcolor, seg_box.border = card_bg, ft.Border.all(1, border_col)

        for seg, m_key, lbl_key in ((seg_day, "day", "mode_day"), (seg_week, "week", "mode_week"), (seg_cust, "custom", "mode_custom")):
            active = (s_state["mode"] == m_key)
            seg.bgcolor = ("#F5F6FA" if cfg["dark"] else "#1A1D1F") if active else "transparent"
            seg.content.value = t[lbl_key]
            seg.content.color = ("#121417" if cfg["dark"] else "#FFFFFF") if active else sub_col

        for b, ic, tx, lbl, dt in ((from_btn, from_icon, from_txt, t["from_lbl"], s_state["from"]), (to_btn, to_icon, to_txt, t["to_lbl"], s_state["to"])):
            b.bgcolor, b.border = card_bg, ft.Border.all(1.2, outline_col)
            ic.color, tx.color = txt_col, txt_col
            tx.value = f"{lbl}: {dt.strftime('%d.%m.%Y')}"

        range_row.visible = (s_state["mode"] == "custom")

        sel_d = state["date"]
        if s_state["mode"] == "day":
            d1 = d2 = sel_d
        elif s_state["mode"] == "week":
            d1 = sel_d - timedelta(days=sel_d.weekday())
            d2 = d1 + timedelta(days=6)
        else:
            d1, d2 = s_state["from"], s_state["to"]

        res = calc_period_stats(eaten_history, water_history, activity_history, d1, d2)
        period_lbl.value = f"{d1.strftime('%d.%m.%Y')} — {d2.strftime('%d.%m.%Y')} • {t['active_days_lbl']}: {res['active_days']}/{res['total_days']}"
        period_lbl.color = sub_col

        for c in (summary_card, bars_card, macros_card):
            c.bgcolor, c.border = card_bg, ft.Border.all(1, border_col)

        ak, ap, af, ac = res["avg_k"], res["avg_p"], res["avg_f"], res["avg_c"]
        goal_k = target_norm["kcal"] + res["avg_burned"]

        summary_card.content = ft.Column(spacing=12, controls=[
            ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                ft.Column(spacing=2, controls=[
                    ft.Text(t["avg_day_lbl"], size=12, color=sub_col),
                    ft.Text(f"{ak:.0f} / {goal_k} {t['kcal']}", size=22, weight=ft.FontWeight.BOLD, color=txt_col),
                ]),
                ft.Container(
                    bgcolor="#FFF3E0", padding=ft.Padding.symmetric(horizontal=10, vertical=6), border_radius=12,
                    content=ft.Text(f"🔥 -{res['avg_burned']} {t['kcal']}\n👟 {res['avg_steps']} {t['steps']}", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_800),
                ),
            ]),
            ft.ProgressBar(value=min(ak / goal_k, 1.0) if goal_k > 0 else 0, height=8, border_radius=4, color=ft.Colors.RED_500 if ak > goal_k else ft.Colors.BLUE_500, bgcolor=border_col),
            ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                ft.Text(f"💧 {t['water']}: {res['avg_water']} / 2000 {t['ml']}", size=12, color=ft.Colors.CYAN_600, weight=ft.FontWeight.W_600),
                ft.Text(f"{t['eaten_lbl']}: {ak:.0f} {t['kcal']}", size=12, color=sub_col),
            ]),
        ])

        bars_card.visible = (1 < len(res["days"]) <= 14)
        if bars_card.visible:
            nk = goal_k or 2000
            day_cols = []
            for item in res["days"]:
                ratio = min(item["k"] / nk, 1.2)
                h = max(6, round(70 * (ratio / 1.2)))
                col = ft.Colors.RED_500 if item["k"] > nk else (ft.Colors.BLUE_500 if item["k"] > 0 else border_col)
                day_cols.append(ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=3, controls=[
                    ft.Text(f"{item['k']:.0f}" if item["k"] > 0 else "0", size=9, color=sub_col),
                    ft.Container(width=20, height=h, bgcolor=col, border_radius=6),
                    ft.Text(t["weekdays"][item["date"].weekday()], size=11, weight=ft.FontWeight.BOLD, color=txt_col),
                ]))
            bars_card.content = ft.Row(alignment=ft.MainAxisAlignment.SPACE_AROUND, vertical_alignment=ft.CrossAxisAlignment.END, controls=day_cols)

        kp, kf, kc = ap * 4, af * 9, ac * 4
        tot_mk = kp + kf + kc
        pp = round(kp / tot_mk * 100) if tot_mk > 0 else 0
        pf = round(kf / tot_mk * 100) if tot_mk > 0 else 0
        pc = max(0, 100 - pp - pf) if tot_mk > 0 else 0

        macro_rows = []
        for col, name, cur, goal, pct in (
            (ft.Colors.PURPLE_400, t["carbs_full"], ac, target_norm["c"], pc),
            (ft.Colors.BLUE_500, t["proteins_full"], ap, target_norm["p"], pp),
            (ft.Colors.AMBER_500, t["fats_full"], af, target_norm["f"], pf),
        ):
            macro_rows.append(ft.Column(spacing=4, controls=[
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                    ft.Row(spacing=6, controls=[ft.Container(width=10, height=10, bgcolor=col, border_radius=3), ft.Text(f"{name} ({pct}%)", size=13, weight=ft.FontWeight.W_600, color=txt_col)]),
                    ft.Text(f"{cur:.1f} / {goal} {t['g']}", size=13, color=sub_col),
                ]),
                ft.ProgressBar(value=min(cur / goal, 1.0) if goal > 0 else 0, height=6, border_radius=4, color=col, bgcolor=border_col),
            ]))
        macros_card.content = ft.Column(spacing=12, controls=macro_rows)

    return ft.Column(expand=True, spacing=12, scroll=ft.ScrollMode.AUTO, controls=[
        title_txt, seg_box, range_row, period_lbl, summary_card, bars_card, macros_card,
    ]), update_chart
