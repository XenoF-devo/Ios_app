import flet as ft

def build_product_dialog(page: ft.Page, products_db: dict, product_dropdown: ft.Dropdown, on_db_changed):
    state = {"photo": None, "edit_name": None}
    num_filter = ft.InputFilter(allow=True, regex_string=r"^[0-9]*[.,]?[0-9]*$", replacement_string="")

    title_text = ft.Text("Новый продукт (на 100 г)", size=18, weight=ft.FontWeight.BOLD, color="#1A1D1F")

    def styled_tf(label, filter_obj=None, expand=False, color="#1A1D1F"):
        return ft.TextField(
            label=label, label_style=ft.TextStyle(size=12, color=color),
            keyboard_type=ft.KeyboardType.NUMBER if filter_obj else ft.KeyboardType.TEXT,
            input_filter=filter_obj, expand=expand, height=48, content_padding=10,
            bgcolor="#F5F6FA", border_radius=12, border_color="transparent", text_size=14,
        )

    name_tf = styled_tf("Название продукта")
    k_tf = styled_tf("Ккал", num_filter, expand=True)
    p_tf = styled_tf("Белки (г)", num_filter, expand=True, color=ft.Colors.BLUE_600)
    f_tf = styled_tf("Жиры (г)", num_filter, expand=True, color=ft.Colors.AMBER_700)
    c_tf = styled_tf("Углеводы (г)", num_filter, expand=True, color=ft.Colors.PURPLE_500)

    photo_preview = ft.Image(src="", width=52, height=52, fit=ft.BoxFit.COVER, border_radius=10, visible=False)
    photo_status = ft.Text("Фото не выбрано", size=12, color="#6F767E", expand=True)

    file_picker = ft.FilePicker()
    page.services.append(file_picker)

    async def pick_photo_click(e):
        files = await file_picker.pick_files(
            dialog_title="Выберите фото продукта",
            allow_multiple=False,
            file_type=ft.FilePickerFileType.IMAGE,
        )
        if files and len(files) > 0:
            path = files[0].path
            state["photo"] = path
            photo_preview.src = path
            photo_preview.visible = True
            photo_status.value = files[0].name
            page.update()

    def parse_num(val: str) -> float:
        try:
            return float((val or "0").strip().replace(",", "."))
        except ValueError:
            return 0.0

    def open_dialog(edit_name: str = None):
        state["edit_name"] = edit_name
        name_tf.error_text = None
        if edit_name and edit_name in products_db:
            title_text.value = "Редактировать продукт"
            data = products_db[edit_name]
            name_tf.value = edit_name
            k_tf.value, p_tf.value, f_tf.value, c_tf.value = str(data[0]), str(data[1]), str(data[2]), str(data[3])
            state["photo"] = data[4] if len(data) > 4 else None
            photo_preview.src = state["photo"] or ""
            photo_preview.visible = bool(state["photo"])
            photo_status.value = "Текущее фото" if state["photo"] else "Фото не выбрано"
        else:
            title_text.value = "Новый продукт (100 г)"
            name_tf.value = k_tf.value = p_tf.value = f_tf.value = c_tf.value = ""
            state["photo"] = None
            photo_preview.visible = False
            photo_status.value = "Фото не выбрано"
        page.show_dialog(dialog)

    def save_product_click(e):
        title = (name_tf.value or "").strip()
        if not title:
            name_tf.error_text = "Введите название"
            page.update()
            return

        if state["edit_name"] and state["edit_name"] != title and state["edit_name"] in products_db:
            del products_db[state["edit_name"]]

        products_db[title] = [
            parse_num(k_tf.value), parse_num(p_tf.value),
            parse_num(f_tf.value), parse_num(c_tf.value), state["photo"],
        ]
        product_dropdown.options = [ft.dropdown.Option(n) for n in products_db.keys()]
        product_dropdown.value = title
        on_db_changed()
        page.pop_dialog()
        page.update()

    photo_box = ft.Container(
        bgcolor="#F5F6FA", padding=8, border_radius=12,
        content=ft.Row([
            ft.OutlinedButton("Фото", icon=ft.Icons.CAMERA_ALT, on_click=pick_photo_click),
            photo_status,
            photo_preview,
        ], spacing=8),
    )

    dialog = ft.AlertDialog(
        bgcolor="#FFFFFF",
        shape=ft.RoundedRectangleBorder(radius=22),
        title=title_text,
        content=ft.Column(tight=True, width=300, spacing=10, controls=[
            name_tf,
            ft.Row([k_tf, p_tf], spacing=8),
            ft.Row([f_tf, c_tf], spacing=8),
            photo_box,
        ]),
        actions=[
            ft.TextButton("Отмена", on_click=lambda e: page.pop_dialog()),
            ft.FilledButton("Сохранить", on_click=save_product_click, style=ft.ButtonStyle(bgcolor="#1A1D1F", color="#FFFFFF")),
        ],
    )

    return open_dialog
