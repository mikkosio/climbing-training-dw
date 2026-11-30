import re

def map_experience(raw_exp):
    s = str(raw_exp).strip()
    if s == "More than 15 years":
        return ("10+ yrs", 5)

    # regex to grab starting year
    m = re.match(r"^(\d*(?:\.\d+)?)\s*-", s)
    start_yr = float(m.group(1)) if m else 0.0

    if start_yr < 1.0:
        return ("<1 yr", 1)
    elif start_yr < 3.0:
        return ("1-3 yrs", 2)
    elif start_yr < 6.0:
        return ("3-6 yrs", 3)
    elif start_yr < 10.0:
        return ("6-10 yrs", 4)
    else:
        return ("10+ yrs", 5)

def map_hangboard_band(sessions):
    if sessions == 0:
        return ("0x / wk", 1)
    elif sessions <= 2:
        return ("1-2x / wk", 2)
    else:
        return ("3+x / wk", 3)

def map_training_hours_band(hours):
    if hours == 0:
        return ("0 hrs", 1)
    elif hours <= 3:
        return ("1-3 hrs", 2)
    elif hours <= 6:
        return ("4-6 hrs", 3)
    else:
        return ("7+ hrs", 4)