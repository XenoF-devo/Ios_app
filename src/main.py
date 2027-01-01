from datetime import date, datetime
import flet as ft
from core.storage import load_app_data, save_app_data
from core.meals_config import get_default_meals
from core.i18n import TEXTS
from dialogs.product_dialog import build_product_dialog
from dialogs.activity_dialog import build_activity_dialog
from dialogs.add_meal_dialog import build_add_meal_dialog
from views.diary_view import build_diary_view
from views.nutrition_view import build_nutrition_view
from views.sport_view import build_sport_view
from views.calc_view import build_calc_view
from views.stats_view import build_stats_view
from views.settings_view import build_settings_view, THEMES

def main(page: ft.Page):
    page.padding = 0
    if page.platform != ft.PagePlatform.IOS:
        page.window.width = 390
        page.window.height = 760
        page.window.resizable = False
        page.window.maximizable = False

    products_db, eaten_history, water_history, activity_history, workouts_history, body_history, saved_meals, target_norm, saved_lang, saved_theme, saved_bg = load_app_data(page)
    meals_list = saved_meals if saved_meals is not None else get_default_meals(saved_lang)
    state = {"date": date.today(), "lang": saved_lang, "theme": saved_theme, "bg_image": saved_bg, "edit_idx": None}

    edit_grams_tf = ft.TextField(keyboard_type=ft.KeyboardType.NUMBER, input_filter=ft.NumbersOnlyInputFilter())
    def save_edited_grams(e):
        idx = state["edit_idx"]
        day_items = eaten_history.get(state["date"].isoformat(), [])
        if idx is not None and 0 <= idx < len(day_items) and edit_grams_tf.value:
            new_g = int(edit_grams_tf.value)
            if new_g > 0:
                ratio = new_g / (day_items[idx]["grams"] or 100)
                for k in ("k", "p", "f", "c"):
                    day_items[idx][k] *= ratio
                day_items[idx]["grams"] = new_g
                page.pop_dialog()
                sync_and_update()

    edit_grams_dlg = ft.AlertDialog(title=ft.Text("Изменить вес"), content=edit_grams_tf, actions=[
        ft.TextButton("Отмена", on_click=lambda e: page.pop_dialog()),
        ft.FilledButton("Сохранить", on_click=save_edited_grams),
    ])

    def open_edit_grams(idx):
        day_items = eaten_history.get(state["date"].isoformat(), [])
        state["edit_idx"] = idx
        edit_grams_dlg.title.value = TEXTS[state["lang"]]["edit_grams_title"]
        edit_grams_tf.value = str(day_items[idx]["grams"])
        page.show_dialog(edit_grams_dlg)

    dummy_dd = ft.Dropdown()
    open_prod_dlg = build_product_dialog(page, products_db, dummy_dd, lambda: (refresh_meal_dd(), sync_and_update()))
    open_for_meal, refresh_meal_dd = build_add_meal_dialog(page, products_db, eaten_history, state, lambda: sync_and_update(), open_prod_dlg)
    open_act_dlg = build_activity_dialog(page, activity_history, state, lambda: sync_and_update())
    stats_view, update_stats_chart = build_stats_view(page, eaten_history, water_history, activity_history, target_norm, state)
    diary_view, cal_btn, update_diary = build_diary_view(
        page, eaten_history, water_history, activity_history, workouts_history, meals_list, target_norm, state,
        lambda: sync_and_update(), open_edit_grams, open_act_dlg, open_for_meal
    )
    nutrition_view, update_nutrition = build_nutrition_view(page, eaten_history, products_db, meals_list, state, lambda: sync_and_update())
    sport_view, sport_cal_btn, update_sport = build_sport_view(page, workouts_history, body_history, state, lambda: sync_and_update())
    calc_view, apply_calc_lang = build_calc_view(page, target_norm, state, lambda: sync_and_update())

    date_picker = ft.DatePicker(
        first_date=datetime(2026, 1, 1), last_date=datetime(2036, 12, 31),
        date_picker_mode=ft.DatePickerMode.YEAR,
        on_change=lambda e: (state.update({"date": e.control.value.date() if isinstance(e.control.value, datetime) else e.control.value}), sync_and_update()) if e.control.value else None,
    )
    page.services.append(date_picker)
    cal_btn.on_click = sport_cal_btn.on_click = lambda e: page.show_dialog(date_picker)

    root_wrapper = ft.Container(expand=True, padding=14)

    def apply_theme():
        cfg = THEMES.get(state["theme"], THEMES["light"])
        page.theme_mode = ft.ThemeMode.DARK if cfg["dark"] else ft.ThemeMode.LIGHT
        page.bgcolor = cfg["bg"]
        root_wrapper.bgcolor = cfg["bg"]
        root_wrapper.image = ft.DecorationImage(src=state["bg_image"], fit=ft.BoxFit.COVER, opacity=0.35) if state.get("bg_image") else None
        page.navigation_bar.bgcolor = cfg["card"]
        apply_calc_lang()
        apply_settings_style()

    def sync_and_update():
        save_app_data(page, products_db, eaten_history, water_history, activity_history, workouts_history, body_history, meals_list, target_norm, state["lang"], state["theme"], state["bg_image"])
        page.title = TEXTS[state["lang"]]["app_title"]
        apply_theme()
        update_diary()
        update_nutrition()
        update_sport()
        update_stats_chart()
        page.update()

    def on_lang_change(new_lang):
        state["lang"] = new_lang
        t = TEXTS[state["lang"]]
        for i, k in enumerate(("tab_diary", "tab_nutrition", "tab_sport", "tab_stats", "tab_calc", "tab_settings")):
            page.navigation_bar.destinations[i].label = t[k]
        sync_and_update()

    settings_view, apply_settings_style = build_settings_view(page, state, sync_and_update, on_lang_change)
    views = [diary_view, nutrition_view, sport_view, stats_view, calc_view, settings_view]
    root_wrapper.content = diary_view

    page.navigation_bar = ft.NavigationBar(selected_index=0, on_change=lambda e: (setattr(root_wrapper, "content", views[e.control.selected_index]), sync_and_update()), destinations=[
        ft.NavigationBarDestination(icon=ft.Icons.RESTAURANT, label="Дневник"),
        ft.NavigationBarDestination(icon=ft.Icons.MENU_BOOK, label="Питание"),
        ft.NavigationBarDestination(icon=ft.Icons.FITNESS_CENTER, label="Спорт"),
        ft.NavigationBarDestination(icon=ft.Icons.PIE_CHART, label="Отчёт"),
        ft.NavigationBarDestination(icon=ft.Icons.CALCULATE, label="Норма"),
        ft.NavigationBarDestination(icon=ft.Icons.SETTINGS, label="Опции"),
    ])
    page.add(root_wrapper)
    on_lang_change(state["lang"])

ft.run(main)
