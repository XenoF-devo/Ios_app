import json
import os
from core.logic import DEFAULT_PRODUCTS

def _get_storage_file() -> str:
    data_dir = os.getenv("FLET_APP_STORAGE_DATA") or "."
    os.makedirs(data_dir, exist_ok=True)
    return os.path.join(data_dir, "kbju_data.json")

def load_app_data(page=None):
    path = _get_storage_file()
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return (
                data.get("products_db") or DEFAULT_PRODUCTS.copy(),
                data.get("eaten_history") or {},
                data.get("water_history") or {},
                data.get("activity_history") or {},
                data.get("workouts_history") or {},
                data.get("body_history") or {},
                data.get("meals_list"),
                data.get("target_norm") or {"kcal": 2000, "p": 150, "f": 65, "c": 200},
                data.get("lang") or "ru",
                data.get("theme") or "light",
                data.get("bg_image") or None,
            )
        except Exception:
            pass
    return DEFAULT_PRODUCTS.copy(), {}, {}, {}, {}, {}, None, {"kcal": 2000, "p": 150, "f": 65, "c": 200}, "ru", "light", None

def save_app_data(page, products_db, eaten_history, water_history, activity_history, workouts_history, body_history, meals_list, target_norm, lang="ru", theme="light", bg_image=None):
    path = _get_storage_file()
    data = {
        "products_db": products_db,
        "eaten_history": eaten_history,
        "water_history": water_history,
        "activity_history": activity_history,
        "workouts_history": workouts_history,
        "body_history": body_history,
        "meals_list": meals_list,
        "target_norm": target_norm,
        "lang": lang,
        "theme": theme,
        "bg_image": bg_image,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
