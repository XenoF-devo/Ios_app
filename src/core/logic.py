from datetime import date, timedelta

DEFAULT_PRODUCTS = {
    "Куриная грудка (отварная)": [137, 29.8, 1.8, 0.5],
    "Гречка (вареная)": [110, 4.2, 1.1, 21.3],
    "Рис белый (вареный)": [130, 2.7, 0.3, 28.0],
    "Яйцо куриное": [157, 12.7, 11.5, 0.7],
    "Творог 5%": [121, 17.2, 5.0, 1.8],
    "Овсянка на воде": [88, 3.0, 1.7, 15.0],
    "Банан": [96, 1.5, 0.5, 21.0],
    "Яблоко": [47, 0.4, 0.4, 9.8],
    "Огурец свежий": [15, 0.8, 0.1, 2.8],
    "Масло оливковое": [898, 0.0, 99.8, 0.0],
}

def calculate_kbju_norm(gender: str, age: float, weight: float, height: float, activity: float, goal: float) -> dict:
    bmr = (10 * weight) + (6.25 * height) - (5 * age) + (5 if gender == "male" else -161)
    tdee = bmr * activity * (1 + goal)
    p_grams = round(weight * 1.8)
    f_grams = round(weight * 0.9)
    c_grams = max(round((tdee - (p_grams * 4 + f_grams * 9)) / 4), 50)
    return {"kcal": round(tdee), "p": p_grams, "f": f_grams, "c": c_grams}

def calc_period_stats(eaten_history: dict, water_history: dict, activity_history: dict, start_d: date, end_d: date) -> dict:
    if start_d > end_d:
        start_d, end_d = end_d, start_d

    days_list = []
    curr = start_d
    active_days = 0
    sum_k = sum_p = sum_f = sum_c = 0.0
    sum_water = sum_burned = sum_steps = 0

    while curr <= end_d:
        k_str = curr.isoformat()
        items = eaten_history.get(k_str, [])
        dk = sum(x["k"] for x in items)
        dp = sum(x["p"] for x in items)
        df = sum(x["f"] for x in items)
        dc = sum(x["c"] for x in items)

        w_ml = water_history.get(k_str, 0)
        act = activity_history.get(k_str, {"steps": 0, "burned": 0})
        burned = act.get("burned", 0)
        steps = act.get("steps", 0)

        if items or w_ml > 0 or burned > 0 or steps > 0:
            active_days += 1
            sum_k += dk
            sum_p += dp
            sum_f += df
            sum_c += dc
            sum_water += w_ml
            sum_burned += burned
            sum_steps += steps

        days_list.append({"date": curr, "k": dk, "p": dp, "f": df, "c": dc, "burned": burned})
        curr += timedelta(days=1)

    div = active_days if active_days > 0 else 1
    return {
        "active_days": active_days,
        "total_days": len(days_list),
        "avg_k": sum_k / div,
        "avg_p": sum_p / div,
        "avg_f": sum_f / div,
        "avg_c": sum_c / div,
        "avg_water": round(sum_water / div),
        "avg_burned": round(sum_burned / div),
        "avg_steps": round(sum_steps / div),
        "days": days_list,
    }
