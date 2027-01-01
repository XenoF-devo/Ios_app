import flet as ft
from core.logic import calculate_kbju_norm
from core.i18n import TEXTS
from views.settings_view import THEMES


def build_calc_view(page: ft.Page, target_norm: dict, state: dict, on_norm_updated):
    int_filter = ft.NumbersOnlyInputFilter()
    float_filter = ft.InputFilter(allow=True, regex_string=r"^[0-9]*[.,]?[0-9]*$", replacement_string="")

    title_txt = ft.Text(size=26, weight=ft.FontWeight.BOLD)
    sub_txt = ft.Text(size=13)

    def make_lbl():
        return ft.Text(size=12, weight=ft.FontWeight.W_600)

    lbl_gender, lbl_age, lbl_weight, lbl_height, lbl_act, lbl_goal = (
        make_lbl(), make_lbl(), make_lbl(), make_lbl(), make_lbl(), make_lbl()
    )

    def make_tf(val, f_obj):
        return ft.TextField(
            value=val, keyboard_type=ft.KeyboardType.NUMBER, input_filter=f_obj,
            border_radius=12, border_width=1.2, content_padding=ft.Padding.symmetric(horizontal=12, vertical=10), text_size=14,
        )

    gender_dd = ft.Dropdown(value="male", border_color="transparent", content_padding=ft.Padding.symmetric(horizontal=10, vertical=4), expand=True)
    age_tf = make_tf("28", int_filter)
    weight_tf = make_tf("75", float_filter)
    height_tf = make_tf("178", float_filter)
    activity_dd = ft.Dropdown(value="1.375", border_color="transparent", content_padding=ft.Padding.symmetric(horizontal=10, vertical=4), expand=True)
    goal_dd = ft.Dropdown(value="0", border_color="transparent", content_padding=ft.Padding.symmetric(horizontal=10, vertical=4), expand=True)

    def wrap_dd(dd):
        return ft.Container(border_radius=12, content=ft.Row([dd]))

    box_gender = wrap_dd(gender_dd)
    box_act = wrap_dd(activity_dd)
    box_goal = wrap_dd(goal_dd)

    calc_btn = ft.FilledButton(icon=ft.Icons.CALCULATE, height=46, expand=True)
    calc_result_text = ft.Text(size=14, weight=ft.FontWeight.W_500)

    form_card = ft.Container(padding=16, border_radius=18, content=ft.Column(spacing=12, controls=[
        ft.Column([lbl_gender, box_gender], spacing=4),
        ft.Row([
            ft.Column([lbl_age, age_tf], spacing=4, expand=True),
            ft.Column([lbl_weight, weight_tf], spacing=4, expand=True),
            ft.Column([lbl_height, height_tf], spacing=4, expand=True),
        ], spacing=8),
        ft.Column([lbl_act, box_act], spacing=4),
        ft.Column([lbl_goal, box_goal], spacing=4),
        ft.Row([calc_btn]),
    ]))
    result_card = ft.Container(padding=16, border_radius=18, content=calc_result_text)

    def apply_lang():
        t = TEXTS[state["lang"]]
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        txt_col, sub_col = cfg["text"], cfg["sub"]
        card_bg = cfg["card"] + "E6" if state.get("bg_image") else cfg["card"]
        border_col = "#2C3038" if cfg["dark"] else "#E9ECEF"
        field_bg = "#262A30" if cfg["dark"] else "#F8F9FA"
        outline_col = "#4B5563" if cfg["dark"] else "#CBD5E1"

        title_txt.value, title_txt.color = t["tab_calc"], txt_col
        sub_txt.value, sub_txt.color = t["calc_title"], sub_col
        calc_result_text.color = txt_col

        lbl_gender.value, lbl_age.value, lbl_weight.value = t["gender"], t["age"], t["weight"]
        lbl_height.value, lbl_act.value, lbl_goal.value = t["height"], t["activity"], t["goal"]
        for l in (lbl_gender, lbl_age, lbl_weight, lbl_height, lbl_act, lbl_goal):
            l.color = sub_col

        for c in (form_card, result_card):
            c.bgcolor, c.border = card_bg, ft.Border.all(1, border_col)
        for box in (box_gender, box_act, box_goal):
            box.bgcolor, box.border = field_bg, ft.Border.all(1.2, outline_col)
        for f in (age_tf, weight_tf, height_tf):
            f.bgcolor, f.border_color = field_bg, outline_col

        calc_btn.style = ft.ButtonStyle(bgcolor="#F5F6FA" if cfg["dark"] else "#1A1D1F", color="#121417" if cfg["dark"] else "#FFFFFF")
        gender_dd.options = [ft.dropdown.Option("male", t["male"]), ft.dropdown.Option("female", t["female"])]
        activity_dd.options = [
            ft.dropdown.Option("1.2", t["act_1"]), ft.dropdown.Option("1.375", t["act_2"]),
            ft.dropdown.Option("1.55", t["act_3"]), ft.dropdown.Option("1.725", t["act_4"]),
        ]
        goal_dd.options = [
            ft.dropdown.Option("-0.15", t["goal_loss"]),
            ft.dropdown.Option("0", t["goal_keep"]),
            ft.dropdown.Option("0.15", t["goal_gain"]),
        ]
        calc_btn.content = t["calc_btn"]
        if not calc_result_text.value or calc_result_text.value.startswith(("Нажмите", "Press")):
            calc_result_text.value = t["calc_hint"]

    def on_calc_click(e):
        t = TEXTS[state["lang"]]
        try:
            res = calculate_kbju_norm(
                gender_dd.value, float(age_tf.value.replace(",", ".")),
                float(weight_tf.value.replace(",", ".")), float(height_tf.value.replace(",", ".")),
                float(activity_dd.value), float(goal_dd.value),
            )
            target_norm.update(res)
            calc_result_text.value = (
                f"{t['calc_done']}\n• {res['kcal']} {t['kcal']}\n"
                f"• {t['p']}: {res['p']}{t['g']}  |  {t['f']}: {res['f']}{t['g']}  |  {t['c']}: {res['c']}{t['g']}"
            )
            on_norm_updated()
        except ValueError:
            calc_result_text.value = t["calc_err"]
            page.update()

    calc_btn.on_click = on_calc_click
    apply_lang()

    view = ft.Column(expand=True, spacing=12, scroll=ft.ScrollMode.AUTO, controls=[
        ft.Column([title_txt, sub_txt], spacing=2), form_card, result_card,
    ])
    return view, apply_lang
