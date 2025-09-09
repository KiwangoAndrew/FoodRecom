from datetime import time as dtime, datetime

def current_meal_type(now: datetime | None = None) -> str:
    now = now or datetime.now()
    t = now.time()
    if dtime(5,0) <= t <= dtime(10,0):
        return "Breakfast"
    if dtime(11,0) <= t <= dtime(15,0):
        return "Lunch"
    if dtime(18,0) <= t <= dtime(21,0):
        return "Dinner"
    return "Snack"
