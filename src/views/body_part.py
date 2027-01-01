import flet as ft
from core.i18n import TEXTS
from views.settings_view import THEMES

KEYS = ("weight", "chest", "waist", "biceps", "hips")

def build_body_part(body_history: dict, state: dict, on_sync):
    flt_f = ft.InputFilter(allow=True, regex_string=r"^[0-9]*[.,]?[0-9]*$", replacement_string="")
    lbls = {k: ft.Text(size=12, weight=ft.FontWeight.W_600) for k in KEYS}
    fields = {k: ft.TextField(keyboard_type=ft.KeyboardType.NUMBER, input_filter=flt_f, border_radius=12, border_width=1.2, content_padding=ft.Padding.symmetric(horizontal=12, vertical=10)) for k in KEYS}
    diffs = {k: ft.Text(size=12, weight=ft.FontWeight.BOLD) for k in KEYS}
    save_btn = ft.FilledButton(icon=ft.Icons.CHECK, height=46, expand=True)

    def save_measurements(e):
        rec = {k: float(tf.value.replace(",", ".")) for k, tf in fields.items() if tf.value}
        if rec:
            body_history[state["date"].isoformat()] = rec
            on_sync()

    save_btn.on_click = save_measurements

    card = ft.Container(padding=16, border_radius=18, content=ft.Column(spacing=10, controls=[
        ft.Column([ft.Row([lbls[k], diffs[k]], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), fields[k]], spacing=4)
        for k in KEYS
    ] + [ft.Row([save_btn])]))

    def update_body():
        t = TEXTS[state["lang"]]
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        card_bg = cfg["card"] + "E6" if state.get("bg_image") else cfg["card"]
        border_col = "#2C3038" if cfg["dark"] else "#E9ECEF"
        field_bg = "#262A30" if cfg["dark"] else "#F8F9FA"
        outline = "#4B5563" if cfg["dark"] else "#CBD5E1"
        btn_bg, btn_fg = ("#F5F6FA", "#121417") if cfg["dark"] else ("#1A1D1F", "#FFFFFF")

        card.bgcolor, card.border = card_bg, ft.Border.all(1, border_col)
        save_btn.content, save_btn.style = t["save_meas_btn"], ft.ButtonStyle(bgcolor=btn_bg, color=btn_fg)

        day_key = state["date"].isoformat()
        cur_m = body_history.get(day_key, {})
        prev_dates = sorted([k for k in body_history.keys() if k < day_key])
        prev_m = body_history[prev_dates[-1]] if prev_dates else {}

        for k, tf in fields.items():
            lbls[k].value, lbls[k].color = t[f"m_{k}"], cfg["sub"]
            tf.bgcolor, tf.border_color = field_bg, outline
            tf.value = str(cur_m[k]) if k in cur_m else (str(prev_m[k]) if k in prev_m else "")
            if k in cur_m and k in prev_m and cur_m[k] != prev_m[k]:
                diff = cur_m[k] - prev_m[k]
                diffs[k].value = f"{diff:+.1f}"
                diffs[k].color = ft.Colors.GREEN_500 if (k == "waist" and diff < 0) or (k != "waist" and diff > 0) else ft.Colors.ORANGE_500
            else:
                diffs[k].value = ""

    return card, update_body
