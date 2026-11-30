import pandas as pd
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

def clean_length_cm(val):
    if pd.isna(val):
        return None
    if isinstance(val, (int, float)):
        return round(float(val), 1) if 100 <= val <= 230 else None
    s = str(val).strip().lower()
    m_ft = re.search(r"(\d+)\s*ft\s*(\d+)", s)
    if m_ft:
        cm = (int(m_ft.group(1)) * 12 + int(m_ft.group(2))) * 2.54
        return round(cm, 1) if 100 <= cm <= 230 else None
    m_num = re.search(r"(\d+(?:[.,]\d+)?)", s)
    if m_num:
        num = float(m_num.group(1).replace(",", "."))
        return round(num, 1) if 100 <= num <= 230 else None
    return None


def clean_weight_kg(val):
    if pd.isna(val):
        return None
    if isinstance(val, (int, float)):
        return round(float(val), 1) if 30 <= val <= 160 else None
    s = str(val).strip().lower()
    # Handle "135 pounds....so....65 kg?" -> prefer explicit kg if present
    m_kg = re.search(r"(\d+(?:[.,]\d+)?)\s*kg", s)
    if m_kg:
        num = float(m_kg.group(1).replace(",", "."))
        return round(num, 1) if 30 <= num <= 160 else None
    # Handle range like "51-53..."
    m_range = re.search(r"(\d+(?:[.,]\d+)?)\s*-\s*(\d+(?:[.,]\d+)?)", s)
    if m_range:
        avg = (float(m_range.group(1).replace(",", ".")) + float(m_range.group(2).replace(",", "."))) / 2
        return round(avg, 1) if 30 <= avg <= 160 else None
    m_num = re.search(r"(\d+(?:[.,]\d+)?)", s)
    if m_num:
        num = float(m_num.group(1).replace(",", "."))
        return round(num, 1) if 30 <= num <= 160 else None
    return None


def clean_reps(val):
    if pd.isna(val):
        return None
    if isinstance(val, (int, float)):
        v = int(round(val))
        return v if 0 <= v <= 300 else None
    s = str(val).strip().lower()
    # Exclude set notation ("3 x 8") or timed sets ("70/1min")
    if "x" in s or "/" in s or "handstand" in s:
        return None
    # Handle ranges like "15-20" or "30-40"
    m_range = re.search(r"(\d+)\s*-\s*(\d+)", s)
    if m_range:
        return round((int(m_range.group(1)) + int(m_range.group(2))) / 2)
    # Extract integer from strings like ">20", "15+", "25ish", "12? I don't..."
    m_num = re.search(r"(\d+)", s)
    if m_num:
        v = int(m_num.group(1))
        return v if 0 <= v <= 300 else None
    return None