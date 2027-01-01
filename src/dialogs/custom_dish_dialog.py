import flet as ft

def build_custom_dish_dialog(page: ft.Page, products_db: dict, on_saved):
    edit_state = {"old_name": None}

    name_tf = ft.TextField(label="Название блюда", dense=True)
    cat_dd = ft.Dropdown(
        label="Приём пищи", value="0", dense=True,
        options=[
            ft.dropdown.Option("0", "Завтрак"),
            ft.dropdown.Option("1", "Обед"),
            ft.dropdown.Option("2", "Ужин"),
            ft.dropdown.Option("3", "Полдник / Перекус"),
        ],
    )
    grams_tf = ft.TextField(label="Базовая порция (г)", value="250", dense=True, keyboard_type=ft.KeyboardType.NUMBER)
    kcal_tf = ft.TextField(label="Ккал на 100 г", dense=True, keyboard_type=ft.KeyboardType.NUMBER)
    p_tf = ft.TextField(label="Б (г)", expand=True, dense=True, keyboard_type=ft.KeyboardType.NUMBER)
    f_tf = ft.TextField(label="Ж (г)", expand=True, dense=True, keyboard_type=ft.KeyboardType.NUMBER)
    c_tf = ft.TextField(label="У (г)", expand=True, dense=True, keyboard_type=ft.KeyboardType.NUMBER)

    def delete_dish(e):
        old = edit_state["old_name"]
        if old and old in products_db:
            del products_db[old]
        page.pop_dialog()
        on_saved(int(cat_dd.value or 0), deleted=True)

    del_btn = ft.TextButton("Удалить", style=ft.ButtonStyle(color=ft.Colors.RED_500), visible=False, on_click=delete_dish)

    def save_dish(e):
        title = (name_tf.value or "").strip()
        if not title:
            return
        try:
            cat_idx = int(cat_dd.value or 0)
            base_g = max(50, int(float(grams_tf.value or 250)))
            old = edit_state["old_name"]
            if old and old != title and old in products_db:
                del products_db[old]
            products_db[title] = [
                float((kcal_tf.value or "0").replace(",", ".")),
                float((p_tf.value or "0").replace(",", ".")),
                float((f_tf.value or "0").replace(",", ".")),
                float((c_tf.value or "0").replace(",", ".")),
                "",
                cat_idx,
                base_g,
            ]
            page.pop_dialog()
            on_saved(cat_idx, deleted=False)
        except ValueError:
            pass

    dlg = ft.AlertDialog(
        title=ft.Text("➕ Своё блюдо"),
        content=ft.Column(tight=True, spacing=8, controls=[
            name_tf, cat_dd, grams_tf, kcal_tf, ft.Row(spacing=6, controls=[p_tf, f_tf, c_tf]),
        ]),
        actions=[
            del_btn,
            ft.TextButton("Отмена", on_click=lambda e: page.pop_dialog()),
            ft.FilledButton("Сохранить", on_click=save_dish),
        ],
    )

    def open_dialog(dish_name: str | None = None):
        edit_state["old_name"] = dish_name
        if dish_name and dish_name in products_db and len(products_db[dish_name]) >= 7:
            info = products_db[dish_name]
            dlg.title.value = "✏️ Редактировать блюдо"
            name_tf.value = dish_name
            kcal_tf.value = str(info[0])
            p_tf.value = str(info[1])
            f_tf.value = str(info[2])
            c_tf.value = str(info[3])
            cat_dd.value = str(info[5])
            grams_tf.value = str(info[6])
            del_btn.visible = True
        else:
            dlg.title.value = "➕ Своё блюдо"
            name_tf.value = kcal_tf.value = p_tf.value = f_tf.value = c_tf.value = ""
            grams_tf.value = "250"
            del_btn.visible = False
        page.show_dialog(dlg)

    return open_dialog
