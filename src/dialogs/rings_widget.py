import flet as ft
from core.i18n import TEXTS
from views.settings_view import THEMES


def build_rings_widget(on_burned_click):
    eaten_val = ft.Text("0", size=18, weight=ft.FontWeight.BOLD)
    eaten_lbl = ft.Text("Съедено", size=12)

    burned_val = ft.Text("0", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_500)
    burned_lbl = ft.Text("Сожжено", size=12)

    rem_ring = ft.ProgressRing(value=0, width=116, height=116, stroke_width=10, color=ft.Colors.BLUE_500)
    rem_val = ft.Text("2000", size=24, weight=ft.FontWeight.BOLD)
    rem_lbl = ft.Text("Осталось", size=12)

    center_stack = ft.Stack(
        width=116, height=116,
        controls=[
            rem_ring,
            ft.Container(
                width=116, height=116, alignment=ft.Alignment.CENTER,
                content=ft.Column([rem_val, rem_lbl], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=0),
            ),
        ],
    )

    def make_macro_col(color):
        title = ft.Text("Углеводы", size=12, weight=ft.FontWeight.W_500)
        bar = ft.ProgressBar(value=0, width=78, height=6, color=color, border_radius=4)
        val = ft.Text("0 / 200 г", size=12, weight=ft.FontWeight.BOLD)
        col = ft.Column([title, bar, val], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5)
        return title, bar, val, col

    c_lbl, c_bar, c_val, c_col = make_macro_col(ft.Colors.PURPLE_400)
    p_lbl, p_bar, p_val, p_col = make_macro_col(ft.Colors.BLUE_500)
    f_lbl, f_bar, f_val, f_col = make_macro_col(ft.Colors.AMBER_500)

    widget = ft.Container(
        padding=16,
        border_radius=18,
        content=ft.Column(
            spacing=16,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_AROUND,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Column([eaten_val, eaten_lbl], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
                        center_stack,
                        ft.Container(
                            padding=6, border_radius=10, on_click=lambda e: on_burned_click(),
                            content=ft.Column([burned_val, burned_lbl], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
                        ),
                    ],
                ),
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_AROUND, controls=[c_col, p_col, f_col]),
            ],
        ),
    )

    def update_rings(tot_k, tot_p, tot_f, tot_c, burned, target_norm: dict, state: dict):
        t = TEXTS[state["lang"]]
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        txt_col, sub_col = cfg["text"], cfg["sub"]
        track_col = "#2C3038" if cfg["dark"] else "#E9ECEF"

        widget.bgcolor = cfg["card"] + "E6" if state.get("bg_image") else cfg["card"]
        widget.border = ft.Border.all(1, track_col)

        nk, np, nf, nc = target_norm["kcal"], target_norm["p"], target_norm["f"], target_norm["c"]
        total_budget = nk + burned
        remaining = max(0, total_budget - tot_k)

        eaten_val.value, eaten_val.color = f"{tot_k:.0f}", txt_col
        eaten_lbl.value, eaten_lbl.color = t["eaten_lbl"], sub_col
        burned_val.value = f"{burned:.0f}"
        burned_lbl.value, burned_lbl.color = t["burned_lbl"], sub_col
        rem_val.value, rem_val.color = f"{remaining:.0f}", txt_col
        rem_lbl.value, rem_lbl.color = t["remaining_lbl"], sub_col

        rem_ring.bgcolor = track_col
        rem_ring.value = min(tot_k / total_budget, 1.0) if total_budget > 0 else 0
        rem_ring.color = ft.Colors.RED_500 if tot_k > total_budget else ft.Colors.BLUE_500

        for lbl, bar, val, name, cur, mx in (
            (c_lbl, c_bar, c_val, t["carbs_full"], tot_c, nc),
            (p_lbl, p_bar, p_val, t["proteins_full"], tot_p, np),
            (f_lbl, f_bar, f_val, t["fats_full"], tot_f, nf),
        ):
            lbl.value, lbl.color = name, sub_col
            bar.bgcolor = track_col
            bar.value = min(cur / mx, 1.0) if mx > 0 else 0
            val.value, val.color = f"{cur:.0f} / {mx} {t['g']}", txt_col

    return widget, update_rings
