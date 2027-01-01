import re
import flet as ft
from core.i18n import TEXTS
from views.settings_view import THEMES


def build_activity_dialog(page: ft.Page, activity_history: dict, state: dict, on_sync):
    int_filter = ft.NumbersOnlyInputFilter()
    title_txt = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    steps_tf = ft.TextField(keyboard_type=ft.KeyboardType.NUMBER, input_filter=int_filter, border_radius=12, border_color="transparent", content_padding=10)
    burned_tf = ft.TextField(keyboard_type=ft.KeyboardType.NUMBER, input_filter=int_filter, border_radius=12, border_color="transparent", content_padding=10)
    status_txt = ft.Text(size=12, color=ft.Colors.ORANGE_500, weight=ft.FontWeight.W_600)
    paste_btn = ft.OutlinedButton(icon=ft.Icons.WATCH, height=42)
    save_btn = ft.FilledButton(height=42)
    cancel_btn = ft.TextButton(on_click=lambda e: page.pop_dialog())

    async def import_from_clipboard(e):
        t = TEXTS[state["lang"]]
        raw = await page.get_clipboard_async() if hasattr(page, "get_clipboard_async") else ""
        nums = re.findall(r"\d+", str(raw or ""))
        if len(nums) >= 2:
            steps_tf.value, burned_tf.value = nums[0], nums[1]
            status_txt.value = t["watch_ok"]
        elif len(nums) == 1:
            burned_tf.value = nums[0]
            status_txt.value = t["watch_ok"]
        else:
            status_txt.value = t["watch_err"]
        page.update()

    paste_btn.on_click = import_from_clipboard

    def save_activity(e):
        day_key = state["date"].isoformat()
        s_val = int(steps_tf.value) if steps_tf.value else 0
        b_val = int(burned_tf.value) if burned_tf.value else 0
        activity_history[day_key] = {"steps": s_val, "burned": b_val}
        page.pop_dialog()
        on_sync()

    save_btn.on_click = save_activity

    dialog = ft.AlertDialog(
        shape=ft.RoundedRectangleBorder(radius=22),
        title=title_txt,
        content=ft.Column(tight=True, width=300, spacing=10, controls=[paste_btn, status_txt, steps_tf, burned_tf]),
        actions=[cancel_btn, save_btn],
    )

    def open_dialog():
        t = TEXTS[state["lang"]]
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        field_bg = "#262A30" if cfg["dark"] else "#F5F6FA"

        dialog.bgcolor = cfg["card"]
        title_txt.value, title_txt.color = t["act_dlg_title"], cfg["text"]
        steps_tf.label, burned_tf.label = t["steps_input"], t["burned_input"]
        steps_tf.bgcolor = burned_tf.bgcolor = field_bg
        save_btn.style = ft.ButtonStyle(bgcolor="#F5F6FA" if cfg["dark"] else "#1A1D1F", color="#121417" if cfg["dark"] else "#FFFFFF")

        day_act = activity_history.get(state["date"].isoformat(), {"steps": 0, "burned": 0})
        paste_btn.content, save_btn.content, cancel_btn.content = t["paste_watch"], t["save"], t["cancel"]
        steps_tf.value = str(day_act.get("steps", 0))
        burned_tf.value = str(day_act.get("burned", 0))
        status_txt.value = ""
        page.show_dialog(dialog)

    return open_dialog
