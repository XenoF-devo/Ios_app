GOAL_COEFS = {
    "lose": {"M": 26.0, "F": 23.0},
    "maintain": {"M": 31.0, "F": 28.0},
    "gain": {"M": 37.0, "F": 33.0},
}

# Доли дневных калорий на Б / Ж / У по целям
GOAL_MACRO_RATIOS = {
    "lose": (0.30, 0.30, 0.40),
    "maintain": (0.25, 0.30, 0.45),
    "gain": (0.25, 0.25, 0.50),
}

DISHES_POOL = {
    0: [
        ("b1", "Овсянка на воде + 2 варёных яйца", "Oatmeal + 2 boiled eggs", 240, 142, 7.6, 5.1, 16.2),
        ("b2", "Сырники из творога 5% + сметана 15%", "Cottage cheese pancakes + sour cream", 230, 188, 13.8, 8.2, 14.5),
        ("b3", "Омлет из 3 яиц с молоком + бородинский хлеб", "3-egg omelet + rye bread", 240, 164, 10.8, 9.4, 9.2),
        ("b4", "Гречка с молоком 2.5% + сливочное масло", "Buckwheat with milk & butter", 280, 136, 5.4, 4.2, 18.8),
        ("b5", "Творог 5% + банан + ложка мёда", "Cottage cheese 5% + banana + honey", 230, 144, 12.2, 4.1, 14.8),
        ("b6", "Яичница-глазунья + тост с сыром Российским", "Fried eggs + cheese toast", 220, 212, 12.4, 14.2, 8.6),
        ("b7", "Рисовая каша на молоке + изюм + орехи", "Milk rice porridge + raisins & nuts", 270, 158, 4.8, 4.6, 24.2),
        ("b8", "Лаваш с творожным сыром, яйцом и зеленью", "Lavash wrap with cream cheese & egg", 210, 184, 10.2, 8.8, 15.6),
        ("b9", "Овсяноблин с твёрдым сыром и ветчиной из индейки", "Oat pancake with cheese & turkey ham", 220, 176, 12.6, 7.9, 13.4),
        ("b10", "Пшённая каша на молоке + тыква / яблоко", "Millet milk porridge with apple", 280, 132, 4.4, 3.5, 20.5),
    ],
    1: [
        ("l1", "Куриная грудка + гречка + салат из огурцов и помидоров", "Chicken breast + buckwheat + fresh salad", 360, 130, 14.2, 2.3, 13.2),
        ("l2", "Говядина тушёная + макароны тв. сортов + овощи", "Stewed beef + durum pasta + veggies", 380, 154, 12.8, 5.2, 13.8),
        ("l3", "Котлеты из индейки на пару + картофельное пюре", "Steamed turkey patties + mashed potatoes", 370, 134, 11.8, 4.2, 12.4),
        ("l4", "Борщ на говядине + сметана + кусочек хлеба", "Beef borscht + sour cream + rye bread", 420, 96, 6.4, 4.1, 8.2),
        ("l5", "Куриное бедро без кожи + рис + лечо овощное", "Chicken thigh + rice + bell pepper lecho", 370, 148, 12.2, 4.8, 14.0),
        ("l6", "Горбуша запечённая + булгур + брокколи", "Baked pink salmon + bulgur + broccoli", 350, 146, 13.6, 4.9, 11.8),
        ("l7", "Тефтели из курицы в томатном соусе + перловка", "Chicken meatballs in tomato sauce + pearl barley", 380, 138, 11.5, 4.4, 13.1),
        ("l8", "Печень куриная тушёная в сметане + гречка", "Stewed chicken liver + buckwheat", 350, 142, 12.6, 5.6, 10.4),
        ("l9", "Плов с куриной грудкой + салат из редиса и огурца", "Chicken breast pilaf + radish salad", 360, 152, 11.8, 4.6, 15.8),
        ("l10", "Суп-лапша куриная + отварная курица + хлебец", "Chicken noodle soup + boiled chicken", 430, 92, 8.5, 2.8, 8.2),
    ],
    2: [
        ("d1", "Минтай запечённый + салат из капусты с маслом", "Baked pollock + cabbage salad", 320, 104, 13.6, 3.8, 4.2),
        ("d2", "Куриная грудка гриль + стручковая фасоль", "Grilled chicken breast + green beans", 310, 112, 16.2, 2.4, 5.4),
        ("d3", "Творожная запеканка без сахара + ягоды", "Sugar-free cottage cheese bake + berries", 260, 138, 14.4, 4.2, 10.6),
        ("d4", "Филе индейки + тушёные кабачки и морковь", "Turkey fillet + stewed zucchini & carrots", 330, 106, 14.8, 2.6, 5.8),
        ("d5", "Скумбрия запечённая + отварной картофель + зелень", "Baked mackerel + boiled potatoes", 310, 168, 12.2, 9.4, 8.6),
        ("d6", "Кальмар отварной + салат из свежих овощей и яйца", "Boiled squid + egg & veggie salad", 300, 108, 15.4, 3.6, 3.4),
        ("d7", "Белковый омлет (3 белка + 1 желток) + помидоры", "Egg white omelet + tomatoes", 280, 94, 11.8, 3.4, 4.1),
        ("d8", "Куриные сердечки тушёные + цветная капуста", "Stewed chicken hearts + cauliflower", 320, 118, 13.2, 5.4, 4.2),
        ("d9", "Горбуша на пару + винегрет без майонеза", "Steamed salmon + beetroot vinaigrette", 330, 124, 12.4, 4.6, 8.4),
        ("d10", "Творог 2% + зелень + огурец + чеснок (несладкий)", "Savory cottage cheese 2% with herbs & cucumber", 260, 92, 14.6, 1.8, 4.2),
    ],
    3: [
        ("s1", "Кефир 1% + яблоко зелёное", "Kefir 1% + green apple", 320, 56, 3.2, 0.8, 8.8),
        ("s2", "Творог 5% + грецкие орехи (15 г)", "Cottage cheese 5% + walnuts", 180, 156, 14.6, 7.8, 4.2),
        ("s3", "Ряженка 2.5% + хлебцы цельнозерновые", "Ryazhenka 2.5% + wholegrain crispbreads", 280, 84, 4.2, 2.6, 10.8),
        ("s4", "Протеиновый коктейль / йогурт греческий + банан", "Greek yogurt / protein shake + banana", 260, 92, 7.4, 1.6, 11.8),
        ("s5", "Горсть миндаля + груша / мандарины", "Handful of almonds + pear / tangerines", 180, 124, 3.6, 6.8, 12.2),
        ("s6", "Бутерброд с адыгейским сыром и огурцом", "Adygea cheese & cucumber sandwich", 160, 174, 10.8, 8.4, 13.6),
        ("s7", "Простокваша / бифидок + ягоды замороженные", "Fermented milk + berries", 280, 68, 3.8, 2.2, 8.2),
        ("s8", "Яйцо варёное + морковь свежая + сыр 20 г", "Boiled egg + fresh carrot + cheese", 180, 128, 9.4, 7.6, 5.4),
        ("s9", "Творожок мягкий 5% + киви / апельсин", "Soft curd 5% + kiwi / orange", 220, 96, 8.8, 3.4, 7.6),
        ("s10", "Какао на молоке 2.5% без сахара + зефир 1 шт", "Unsweetened milk cocoa + 1 marshmallow", 260, 104, 3.6, 2.4, 16.8),
    ],
}

PRESET_MENUS = [
    {"ru": "1. Классика ПП (Гречка и грудка)", "en": "1. Classic Fit", "idx": [0, 0, 0, 0]},
    {"ru": "2. Домашний рацион (Борщ и котлеты)", "en": "2. Home Russian", "idx": [2, 3, 2, 2]},
    {"ru": "3. Сытный белковый (Без голода)", "en": "3. High-Protein", "idx": [5, 1, 1, 1]},
    {"ru": "4. Быстрый (Минимум готовки)", "en": "4. Quick & Easy", "idx": [4, 8, 9, 3]},
    {"ru": "5. Рыбный день (Горбуша и минтай)", "en": "5. Fish & Seafood", "idx": [7, 5, 4, 6]},
    {"ru": "6. Бюджетный (Доступные продукты)", "en": "6. Budget Friendly", "idx": [3, 6, 7, 0]},
    {"ru": "7. Силовой набор (Плотные порции)", "en": "7. Heavy Bulk", "idx": [6, 4, 8, 5]},
    {"ru": "8. Лёгкий разгрузочный", "en": "8. Light & Fresh", "idx": [9, 9, 6, 8]},
    {"ru": "9. Белково-овощной (Сушка)", "en": "9. Lean Shred", "idx": [8, 0, 5, 7]},
    {"ru": "10. Сбалансированный выходного дня", "en": "10. Weekend Balance", "idx": [1, 7, 3, 9]},
]

def get_all_dishes(products_db: dict) -> dict[int, list]:
    merged = {k: list(v) for k, v in DISHES_POOL.items()}
    for name, info in products_db.items():
        if isinstance(info, (list, tuple)) and len(info) >= 7 and info[5] in merged:
            merged[info[5]].append((f"usr_{name}", name, name, info[6], info[0], info[1], info[2], info[3]))
    return merged

def pick_indices_by_macros(shares: dict, goal: str, sex: str, weight_kg: float, products_db: dict) -> tuple[list[int], list[float]]:
    pool = get_all_dishes(products_db)
    total_kcal = weight_kg * GOAL_COEFS[goal][sex]
    rp, rf, rc = GOAL_MACRO_RATIOS[goal]
    day_p, day_f, day_c = (total_kcal * rp) / 4.0, (total_kcal * rf) / 9.0, (total_kcal * rc) / 4.0

    sp, sf, sc = sum(shares["p"]) or 1, sum(shares["f"]) or 1, sum(shares["c"]) or 1
    chosen_idxs, meal_kcals = [], []
    for m in range(4):
        tp, tf, tc = day_p * (shares["p"][m] / sp), day_f * (shares["f"][m] / sf), day_c * (shares["c"][m] / sc)
        mkcal = max(80.0, tp * 4.0 + tf * 9.0 + tc * 4.0)
        meal_kcals.append(mkcal)
        t_sum = (tp + tf + tc) or 1.0
        best_i, best_err = 0, 999.0
        for idx, d in enumerate(pool[m]):
            d_sum = (d[5] + d[6] + d[7]) or 1.0
            err = abs(d[5] / d_sum - tp / t_sum) * 1.4 + abs(d[6] / d_sum - tf / t_sum) + abs(d[7] / d_sum - tc / t_sum) * 1.2
            if err < best_err:
                best_err, best_i = err, idx
        chosen_idxs.append(best_i)
    return chosen_idxs, meal_kcals

def build_scaled_day(dish_indices: list[int], goal: str, sex: str, weight_kg: float, products_db: dict, lang: str = "ru", meal_kcals: list[float] | None = None):
    pool = get_all_dishes(products_db)
    chosen = [pool[m][dish_indices[m] % len(pool[m])] for m in range(4)]
    target_kcal = weight_kg * GOAL_COEFS[goal][sex]
    base_kcal = sum((d[3] / 100.0) * d[4] for d in chosen)
    global_scale = target_kcal / (base_kcal or 1)

    items, totals = [], {"k": 0.0, "p": 0.0, "f": 0.0, "c": 0.0}
    for m_idx, d in enumerate(chosen):
        if meal_kcals:
            raw_g = (meal_kcals[m_idx] / (d[4] or 100.0)) * 100.0
        else:
            raw_g = d[3] * global_scale
        grams = max(30, round(raw_g / 5) * 5)
        mult = grams / 100.0
        item = {
            "name": d[1] if lang == "ru" else d[2], "grams": grams,
            "k": round(d[4] * mult, 1), "p": round(d[5] * mult, 1),
            "f": round(d[6] * mult, 1), "c": round(d[7] * mult, 1), "meal_idx": m_idx,
        }
        items.append(item)
        for k in totals:
            totals[k] += item[k]
    return items, {k: round(v) for k, v in totals.items()}
