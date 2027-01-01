import flet as ft
from core.i18n import TEXTS
from views.settings_view import THEMES
from core.exercises_db import EXERCISES_GUIDE

PRESET_EX = list(EXERCISES_GUIDE.keys())

def build_exercise_dialog(page: ft.Page, workouts_history: dict, state: dict, on_sync):
    int_f = ft.NumbersOnlyInputFilter()
    flt_f = ft.InputFilter(allow=True, regex_string=r"^[0-9]*[.,]?[0-9]*$", replacement_string="")
    d_state = {"edit_idx": None, "manual_kcal": False}

    title_txt = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    def make_lbl():
        return ft.Text(size=12, weight=ft.FontWeight.W_600)

    lbl_name, lbl_w, lbl_k, lbl_s, lbl_r = make_lbl(), make_lbl(), make_lbl(), make_lbl(), make_lbl()

    def make_tf(val, f_obj):
        return ft.TextField(
            value=val, keyboard_type=ft.KeyboardType.NUMBER if f_obj else ft.KeyboardType.TEXT,
            input_filter=f_obj, border_radius=12, border_width=1.2,
            content_padding=ft.Padding.symmetric(horizontal=12, vertical=10), text_size=14,
        )

    name_tf = make_tf("", None)
    w_tf = make_tf("60", flt_f)
    s_tf = make_tf("4", int_f)
    r_tf = make_tf("10", int_f)
    k_tf = make_tf("80", int_f)

    def auto_calc_kcal(e=None):
        if d_state["manual_kcal"]:
            return
        try:
            w = float((w_tf.value or "0").replace(",", "."))
            s = int(s_tf.value or 0)
            r = int(r_tf.value or 0)
            k_tf.value = str(max(15, round(s * r * (1.2 + w * 0.015))))
            page.update()
        except ValueError:
            pass

    w_tf.on_change = s_tf.on_change = r_tf.on_change = auto_calc_kcal
    k_tf.on_change = lambda e: d_state.update({"manual_kcal": True})

    chips_wrap = ft.Row(spacing=6, run_spacing=6, wrap=True)
    save_btn = ft.FilledButton(height=42)
    cancel_btn = ft.TextButton(on_click=lambda e: page.pop_dialog())

    def save_ex(e):
        title = (name_tf.value or "").strip()
        if not title:
            return
        item = {
            "name": title,
            "weight": float((w_tf.value or "0").replace(",", ".")),
            "sets": int(s_tf.value or 1),
            "reps": int(r_tf.value or 1),
            "kcal": int(k_tf.value or 0),
        }
        day_list = workouts_history.setdefault(state["date"].isoformat(), [])
        idx = d_state["edit_idx"]
        if idx is not None and 0 <= idx < len(day_list):
            day_list[idx] = item
        else:
            day_list.append(item)
        page.pop_dialog()
        on_sync()

    save_btn.on_click = save_ex

    dialog = ft.AlertDialog(
        shape=ft.RoundedRectangleBorder(radius=22),
        title=title_txt,
        content=ft.Column(tight=True, width=320, spacing=10, controls=[
            chips_wrap,
            ft.Column([lbl_name, name_tf], spacing=4),
            ft.Row([
                ft.Column([lbl_w, w_tf], spacing=4, expand=True),
                ft.Column([lbl_k, k_tf], spacing=4, expand=True),
            ], spacing=8),
            ft.Row([
                ft.Column([lbl_s, s_tf], spacing=4, expand=True),
                ft.Column([lbl_r, r_tf], spacing=4, expand=True),
            ], spacing=8),
        ]),
        actions=[cancel_btn, save_btn],
    )

    def open_dialog(edit_idx: int = None, preset_name: str = ""):
        t = TEXTS[state["lang"]]
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        field_bg = "#262A30" if cfg["dark"] else "#F8F9FA"
        outline = "#4B5563" if cfg["dark"] else "#CBD5E1"
        d_state["edit_idx"] = edit_idx

        chips_wrap.controls = [
            ft.Container(
                bgcolor=field_bg, padding=ft.Padding.symmetric(horizontal=10, vertical=5),
                border_radius=10, border=ft.Border.all(1, outline),
                on_click=lambda e, v=ex: (setattr(name_tf, "value", v), page.update()),
                content=ft.Text(ex, size=12, color=cfg["text"], weight=ft.FontWeight.W_500),
            ) for ex in PRESET_EX
        ]

        dialog.bgcolor = cfg["card"]
        is_ru = (state["lang"] == "ru")
        title_txt.value = ("Редактировать упражнение" if is_ru else "Edit Exercise") if edit_idx is not None else t["ex_dlg_title"]
        title_txt.color = cfg["text"]

        lbl_name.value, lbl_w.value, lbl_k.value = t["ex_name"], t["ex_weight"], t["ex_kcal"]
        lbl_s.value, lbl_r.value = t["ex_sets"], t["ex_reps"]
        for l in (lbl_name, lbl_w, lbl_k, lbl_s, lbl_r):
            l.color = cfg["sub"]
        for f in (name_tf, w_tf, s_tf, r_tf, k_tf):
            f.bgcolor, f.border_color = field_bg, outline

        day_list = workouts_history.get(state["date"].isoformat(), [])
        if edit_idx is not None and 0 <= edit_idx < len(day_list):
            ex = day_list[edit_idx]
            name_tf.value, w_tf.value = ex["name"], str(ex["weight"])
            s_tf.value, r_tf.value, k_tf.value = str(ex["sets"]), str(ex["reps"]), str(ex["kcal"])
            d_state["manual_kcal"] = True
        else:
            name_tf.value, w_tf.value, s_tf.value, r_tf.value, k_tf.value = preset_name, "60", "4", "10", "80"
            d_state["manual_kcal"] = False

        save_btn.style = ft.ButtonStyle(bgcolor="#F5F6FA" if cfg["dark"] else "#1A1D1F", color="#121417" if cfg["dark"] else "#FFFFFF")
        save_btn.content, cancel_btn.content = t["save"], t["cancel"]
        page.show_dialog(dialog)

    return open_dialog
