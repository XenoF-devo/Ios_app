from concurrent.futures import ThreadPoolExecutor
import json
import os
import re
import shutil
import sys
import urllib.request

sys.path.append("src")
from core.exercises_db import EXERCISES_GUIDE
from core.muscle_mapper import MUSCLES_DIR, get_muscle_image_path

headers = {"User-Agent": "Mozilla/5.0"}
GH_API = "api." + "github.com"
GH_RAW = "raw." + "githubusercontent.com"

tree_url = f"https://{GH_API}/repos/everkinetic/data/git/trees/master?recursive=1"
tree = json.loads(urllib.request.urlopen(urllib.request.Request(tree_url, headers=headers), timeout=15).read().decode("utf-8")).get("tree", [])

meta_files = [n["path"] for n in tree if n["path"].startswith("src/exercises/") and n["path"].endswith(".json")]
print(f"Скачиваем {len(meta_files)} описаний в 20 потоков...")

def fetch_title(mp):
    num_id = mp.split("/")[2]
    try:
        raw = urllib.request.urlopen(f"https://{GH_RAW}/everkinetic/data/master/{mp}", timeout=6).read().decode("utf-8", errors="ignore")
        data = json.loads(raw)
        return num_id, (data.get("title") or data.get("name") or "")
    except Exception:
        return num_id, ""

with ThreadPoolExecutor(max_workers=20) as ex:
    id_to_title = {nid: t for nid, t in ex.map(fetch_title, meta_files) if t}

print(f"Готово! Распознано {len(id_to_title)} упражнений за пару секунд.")

KEYWORDS = {
    "bench_press": ["bench press"],
    "incline_db": ["incline dumbbell", "incline bench"],
    "dips": ["dip"],
    "pullups": ["pull-up", "pull up", "chin-up"],
    "lat_pulldown": ["lat pulldown", "pulldown", "pull-down"],
    "barbell_row": ["bent-over barbell row", "bent-over row", "barbell row", "row"],
    "squat": ["barbell squat", "squat"],
    "deadlift": ["deadlift"],
    "lunges": ["lunge"],
    "shoulder_press": ["shoulder press", "military press", "overhead press"],
    "lateral_raise": ["lateral raise", "side raise"],
    "barbell_curl": ["bicep curl", "barbell curl", "curl"],
    "triceps_pushdown": ["triceps pushdown", "tricep pushdown", "pushdown"],
    "crunches": ["crunch"],
    "cardio_run": ["run", "treadmill", "jog", "high knees"],
}

if os.path.exists(MUSCLES_DIR):
    shutil.rmtree(MUSCLES_DIR)
os.makedirs(MUSCLES_DIR, exist_ok=True)

for name, info in EXERCISES_GUIDE.items():
    eid = info["id"]
    out_path = get_muscle_image_path(eid)
    kws = KEYWORDS.get(eid, [eid])
    matched_id = None
    for kw in kws:
        matched_id = next((nid for nid, title in id_to_title.items() if kw in title.lower()), None)
        if matched_id:
            break
    if matched_id:
        img_url = f"https://{GH_RAW}/everkinetic/data/master/dist/png/{matched_id}-tension.png"
        urllib.request.urlretrieve(img_url, out_path)
        print(f"✅ {name} -> {matched_id}-tension.png ({id_to_title[matched_id]})")
    else:
        print(f"⚠️ Не найдено: {name}")

