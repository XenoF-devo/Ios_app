import flet as ft
from core.meal_plans_db import GOAL_COEFS, GOAL_MACRO_RATIOS
from views.settings_view import THEMES

SPLIT_PRESETS = {
    "even": {"ru": "Равномерно", "p": (25, 35, 30, 10), "f": (30, 35, 25, 10), "c": (30, 40, 20, 10)},
    "morning_carbs": {"ru": "Углеводы утром / Белок вечером", "p": (20, 30, 35, 15), "f": (35, 35, 20, 10), "c": (45, 40, 5, 10)},
    "sport_evening": {"ru": "Тренировка вечером", "p": (20, 30, 35, 15), "f": (35, 30, 20, 15), "c": (25, 35, 30, 10)},
}

def build_macro_split_panel(state: dict, shares: dict, on_rebuild):
    meal_labels = ("Завтрак", "Обед", "Ужин", "Полдник")
    rows_col = ft.Column(spacing=6)
    sliders: dict[tuple[str, int], ft.Slider] = {}
    val_labels: dict[tuple[str, int], ft.Text] = {}

    def apply_preset(key: str):
        p = SPLIT_PRESETS[key]
        for m in ("p", "f", "c"):
            shares[m] = list(p[m])
            for i in range(4):
                sliders[(m, i)].value = shares[m][i]
        on_rebuild()

    preset_row = ft.Row(spacing=4, wrap=True, controls=[
        ft.OutlinedButton(cfg["ru"], on_click=lambda e, k=k: apply_preset(k))
        for k, cfg in SPLIT_PRESETS.items()
    ])

    def on_slide(m_key: str, idx: int, val: float):
        shares[m_key][idx] = int(val)
        on_rebuild()

    for idx, title in enumerate(meal_labels):
        m_controls = []
        for m_key, badge, clr in (("p", "Б", ft.Colors.BLUE_500), ("f", "Ж", ft.Colors.AMBER_600), ("c", "У", ft.Colors.GREEN_600)):
            lbl = ft.Text("0г", size=11, width=36, text_align=ft.TextAlign.RIGHT, weight=ft.FontWeight.BOLD)
            val_labels[(m_key, idx)] = lbl
            sl = ft.Slider(
                min=0, max=60, divisions=12, value=shares[m_key][idx], expand=True, active_color=clr,
                on_change=lambda e, k=m_key, i=idx: on_slide(k, i, e.control.value),
            )
            sliders[(m_key, idx)] = sl
            m_controls.append(ft.Row(spacing=2, controls=[
                ft.Text(badge, size=11, color=clr, weight=ft.FontWeight.BOLD, width=14), sl, lbl,
            ]))
        rows_col.controls.append(ft.Container(
            padding=8, border_radius=10,
            content=ft.Column(spacing=0, controls=[ft.Text(title, size=12, weight=ft.FontWeight.BOLD), *m_controls]),
        ))

    panel = ft.Container(
        visible=False, padding=8, border_radius=12,
        content=ft.Column(spacing=6, controls=[
            ft.Text("🎛 Распределение Б/Ж/У по приёмам (меню перестроится само):", size=12, weight=ft.FontWeight.BOLD),
            preset_row,
            rows_col,
        ]),
    )

    def refresh_labels(goal: str, sex: str, weight_kg: float):
        cfg = THEMES.get(state["theme"], THEMES["light"])
        panel.bgcolor = ft.Colors.with_opacity(0.05, cfg["text"])
        total_kcal = weight_kg * GOAL_COEFS[goal][sex]
        rp, rf, rc = GOAL_MACRO_RATIOS[goal]
        day_g = {"p": (total_kcal * rp) / 4.0, "f": (total_kcal * rf) / 9.0, "c": (total_kcal * rc) / 4.0}
        for m_key in ("p", "f", "c"):
            s_tot = sum(shares[m_key]) or 1
            for i in range(4):
                grams = round(day_g[m_key] * (shares[m_key][i] / s_tot))
                val_labels[(m_key, i)].value = f"{grams}г"
                val_labels[(m_key, i)].color = cfg["text"]

    return panel, refresh_labels
