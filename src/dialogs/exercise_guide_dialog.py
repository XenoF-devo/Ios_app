import flet as ft
from views.settings_view import THEMES
from core.exercises_db import EXERCISES_GUIDE, get_exercise_images

def build_guide_dialog(page: ft.Page, state: dict, on_add_from_guide, on_custom_saved):
    g_state = {"name": "", "phase": 0, "custom_imgs": {}}

    title_txt = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    ex_img = ft.Image(src="placeholder.png", height=175, fit=ft.BoxFit.CONTAIN, border_radius=12, visible=False)
    no_img_txt = ft.Text(size=12, color="#6F767E", text_align=ft.TextAlign.CENTER, visible=False)
    img_box = ft.Container(bgcolor="#FFFFFF", border_radius=14, padding=8, alignment=ft.Alignment.CENTER, content=ft.Column([ex_img, no_img_txt], horizontal_alignment=ft.CrossAxisAlignment.CENTER))

    p0_btn = ft.Container(expand=True, padding=6, border_radius=10, alignment=ft.Alignment.CENTER, content=ft.Text(size=11, weight=ft.FontWeight.BOLD))
    p1_btn = ft.Container(expand=True, padding=6, border_radius=10, alignment=ft.Alignment.CENTER, content=ft.Text(size=11, weight=ft.FontWeight.BOLD))
    p2_btn = ft.Container(expand=True, padding=6, border_radius=10, alignment=ft.Alignment.CENTER, content=ft.Text(size=11, weight=ft.FontWeight.BOLD))
    phase_row = ft.Row([p0_btn, p1_btn, p2_btn], spacing=4)

    img_picker = ft.FilePicker()
    page.services.append(img_picker)

    async def pick_custom_ex_img(e):
        files = await img_picker.pick_files(dialog_title="Выберите фото / схему мышц", allow_multiple=False, file_type=ft.FilePickerFileType.IMAGE)
        if files and len(files) > 0:
            g_state["custom_imgs"][g_state["name"]] = files[0].path
            refresh_phase()
            on_custom_saved()
            page.update()

    pick_img_btn = ft.OutlinedButton(icon=ft.Icons.ADD_PHOTO_ALTERNATE_OUTLINED, height=34, on_click=pick_custom_ex_img)
    prim_txt = ft.Text(size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500)
    sec_txt = ft.Text(size=12, weight=ft.FontWeight.W_500, color=ft.Colors.ORANGE_500)
    muscles_box = ft.Container(padding=10, border_radius=12, content=ft.Column([prim_txt, sec_txt], spacing=3))

    steps_col = ft.Column(spacing=6)
    tip_txt = ft.Text(size=12, weight=ft.FontWeight.W_500, color=ft.Colors.ORANGE_800)
    tip_box = ft.Container(bgcolor="#FFF3E0", padding=10, border_radius=12, content=ft.Row(spacing=8, controls=[
        ft.Icon(ft.Icons.LIGHTBULB_ROUNDED, size=18, color=ft.Colors.ORANGE_600),
        ft.Column([tip_txt], expand=True),
    ]))

    scroll_body = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, height=350, controls=[
        img_box, phase_row, ft.Row([pick_img_btn], alignment=ft.MainAxisAlignment.CENTER), muscles_box, steps_col, tip_box,
    ])

    add_btn = ft.FilledButton(icon=ft.Icons.ADD, height=40)
    close_btn = ft.TextButton(on_click=lambda e: page.pop_dialog())
    add_btn.on_click = lambda e: (page.pop_dialog(), on_add_from_guide(g_state["name"]))

    def refresh_phase():
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        is_ru = (state["lang"] == "ru")
        name = g_state["name"]
        custom = g_state["custom_imgs"].get(name)
        imgs = get_exercise_images(name)
        if custom and len(imgs) >= 3:
            imgs[2] = custom

        phase_row.visible = (len(imgs) >= 3)
        cur_src = imgs[min(g_state["phase"], len(imgs) - 1)] if imgs else ""
        if cur_src:
            ex_img.src, ex_img.visible, no_img_txt.visible = cur_src, True, False
        else:
            ex_img.visible = False
            no_img_txt.value = "Нажмите «Выгрузить всё для оффлайна» в списке\nили загрузите свою схему мышц ниже" if is_ru else "Tap «Save all offline» or pick a custom image"
            no_img_txt.visible = True

        btn_bg, btn_fg = ("#F5F6FA", "#121417") if cfg["dark"] else ("#1A1D1F", "#FFFFFF")
        tabs = ((0, p0_btn, "1. Старт" if is_ru else "1. Start"), (1, p1_btn, "2. Пик" if is_ru else "2. Peak"), (2, p2_btn, "🔴 Мышцы" if is_ru else "🔴 Muscles"))
        for idx, b, lbl in tabs:
            act = (g_state["phase"] == idx)
            b.bgcolor = btn_bg if act else ("#262A30" if cfg["dark"] else "#F0F2F5")
            b.content.value, b.content.color = lbl, (btn_fg if act else cfg["sub"])

    for i, btn in ((0, p0_btn), (1, p1_btn), (2, p2_btn)):
        btn.on_click = lambda e, ii=i: (g_state.update({"phase": ii}), refresh_phase(), page.update())

    dialog = ft.AlertDialog(shape=ft.RoundedRectangleBorder(radius=22), title=title_txt, content=ft.Container(width=320, content=scroll_body), actions=[close_btn, add_btn])

    def open_guide(ex_name: str):
        is_ru = (state["lang"] == "ru")
        cfg = THEMES.get(state.get("theme", "light"), THEMES["light"])
        g_state["name"], g_state["phase"] = ex_name, 0

        info = EXERCISES_GUIDE.get(ex_name) or {
            "primary": "Целевая группа мышц", "secondary": "Мышцы-стабилизаторы",
            "steps": ["Выполните разминочный подход с лёгким весом.", "Контролируйте технику на всей амплитуде движения."],
            "tip": "Следите за ровной спиной и комфортом в суставах.",
        }
        dialog.bgcolor = cfg["card"]
        title_txt.value, title_txt.color = ex_name, cfg["text"]
        pick_img_btn.content = "Своё фото / схема мышц" if is_ru else "Custom photo / muscle map"
        muscles_box.bgcolor = "#2D1A1E" if cfg["dark"] else "#FEF2F2"
        prim_txt.value = f"🔴 Основные: {info['primary']}" if is_ru else f"🔴 Primary: {info['primary']}"
        sec_txt.value = f"🟠 Вспомогательные: {info['secondary']}" if is_ru else f"🟠 Secondary: {info['secondary']}"

        steps_col.controls.clear()
        for idx, step in enumerate(info["steps"], 1):
            steps_col.controls.append(ft.Row(vertical_alignment=ft.CrossAxisAlignment.START, spacing=8, controls=[
                ft.Container(width=20, height=20, border_radius=10, alignment=ft.Alignment.CENTER, bgcolor=ft.Colors.BLUE_500, content=ft.Text(str(idx), size=11, weight=ft.FontWeight.BOLD, color="#FFFFFF")),
                ft.Text(step, size=13, color=cfg["text"], expand=True),
            ]))
        tip_txt.value = info["tip"]
        add_btn.content = "В тренировку" if is_ru else "Add to workout"
        add_btn.style = ft.ButtonStyle(bgcolor="#F5F6FA" if cfg["dark"] else "#1A1D1F", color="#121417" if cfg["dark"] else "#FFFFFF")
        close_btn.content = "Закрыть" if is_ru else "Close"
        refresh_phase()
        page.show_dialog(dialog)

    return open_guide
