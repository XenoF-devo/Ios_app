import io
import os
import urllib.request

MUSCLES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "muscles")
GH_RAW = "raw." + "githubusercontent.com"
WGER_SVG_BASE = f"https://{GH_RAW}/wger-project/wger/master/wger/core/static/images/muscles"

WGER_MUSCLES = {
    "biceps": (1, "front"), "anterior_deltoid": (2, "front"), "serratus": (3, "front"),
    "chest": (4, "front"), "triceps": (5, "back"), "abs": (6, "front"),
    "calves": (7, "back"), "glutes": (8, "back"), "traps": (9, "back"),
    "quads": (10, "front"), "hamstrings": (11, "back"), "lats": (12, "back"),
    "brachialis": (13, "front"), "obliques": (14, "front"), "soleus": (15, "back"),
}

EXERCISE_MUSCLES = {
    "bench_press": (["chest"], ["triceps", "anterior_deltoid"]),
    "incline_db": (["chest", "anterior_deltoid"], ["triceps"]),
    "dips": (["chest", "triceps"], ["anterior_deltoid"]),
    "pullups": (["lats"], ["biceps", "traps"]),
    "lat_pulldown": (["lats"], ["biceps", "traps"]),
    "barbell_row": (["lats", "traps"], ["biceps"]),
    "squat": (["quads", "glutes"], ["hamstrings", "calves"]),
    "deadlift": (["hamstrings", "glutes", "lats"], ["quads", "traps"]),
    "lunges": (["quads", "glutes"], ["hamstrings"]),
    "shoulder_press": (["anterior_deltoid"], ["triceps", "traps"]),
    "lateral_raise": (["anterior_deltoid"], ["traps"]),
    "barbell_curl": (["biceps", "brachialis"], []),
    "triceps_pushdown": (["triceps"], []),
    "crunches": (["abs", "obliques"], []),
    "cardio_run": (["quads", "hamstrings", "calves"], ["glutes", "abs"]),
}

_CACHE = {}

def get_muscle_image_path(ex_id: str) -> str:
    return os.path.join(MUSCLES_DIR, f"{ex_id}_3d.png")

def _load_svg_png(rel_path: str, width: int = 300):
    if rel_path in _CACHE:
        return _CACHE[rel_path]
    from PIL import Image
    from reportlab.graphics import renderPM
    from svglib.svglib import svg2rlg

    req = urllib.request.Request(f"{WGER_SVG_BASE}/{rel_path}", headers={"User-Agent": "Mozilla/5.0"})
    raw_bytes = urllib.request.urlopen(req, timeout=15).read()
    drawing = svg2rlg(io.BytesIO(raw_bytes))
    scale = width / drawing.width
    drawing.width *= scale
    drawing.height *= scale
    drawing.scale(scale, scale)
    png_bytes = renderPM.drawToString(drawing, fmt="PNG", bg=0xFFFFFF)
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    _CACHE[rel_path] = img
    return img

def _tint_layer(img, hex_color: str):
    from PIL import Image
    r, g, b = (int(hex_color[i:i+2], 16) for i in (1, 3, 5))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    px_in, px_out = img.load(), out.load()
    for y in range(img.height):
        for x in range(img.width):
            pr, pg, pb, _ = px_in[x, y]
            if pr < 245 or pg < 245 or pb < 245:
                alpha = min(235, max(130, 255 - min(pr, pg, pb)))
                px_out[x, y] = (r, g, b, alpha)
    return out

def fetch_wger_3d_muscle(ex_id: str) -> bool:
    os.makedirs(MUSCLES_DIR, exist_ok=True)
    out_path = get_muscle_image_path(ex_id)
    if os.path.exists(out_path) and os.path.getsize(out_path) > 1000:
        return True
    try:
        from PIL import Image
        front = _load_svg_png("muscular_system_front.svg").copy()
        back = _load_svg_png("muscular_system_back.svg").copy()
        primary, secondary = EXERCISE_MUSCLES.get(ex_id, (["chest"], []))

        for muscles, color in ((secondary, "#FF7043"), (primary, "#D32F2F")):
            for m_key in muscles:
                if m_key in WGER_MUSCLES:
                    mid, side = WGER_MUSCLES[m_key]
                    layer = _tint_layer(_load_svg_png(f"main/muscle-{mid}.svg"), color)
                    (front if side == "front" else back).alpha_composite(layer)

        gap = 12
        combined = Image.new("RGBA", (front.width + back.width + gap, max(front.height, back.height)), (255, 255, 255, 255))
        combined.alpha_composite(front, (0, 0))
        combined.alpha_composite(back, (front.width + gap, 0))
        combined.convert("RGB").save(out_path, "PNG")
        return os.path.exists(out_path) and os.path.getsize(out_path) > 1000
    except Exception as e:
        print(f"Ошибка рендера {ex_id}: {e}")
        return False
