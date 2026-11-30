import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from etl_helpers import *

load_dotenv()
engine = create_engine(
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)
EXCEL_PATH = os.path.join("data", "Climbharder #V3 (Responses).xlsx")

def populate_climber_profile(conn, df: pd.DataFrame):
    # map experience values to their bands
    exp_mapped = df["How long have you been climbing for?"].apply(map_experience)

    # update df
    df["sex"] = df["Sex"].str.strip()
    df["experience_band"] = exp_mapped.apply(lambda x: x[0])
    df["experience_order"] = exp_mapped.apply(lambda x: x[1])
    df["location"] = df["Where do you climb?"].str.strip()

    # remove duplicates
    profiles = (
        df[["sex", "experience_band", "experience_order", "location"]]
        .drop_duplicates()
    )

    profiles.to_sql("dim_climber_profile", conn, if_exists="append", index=False)

def populate_dim_grade(conn):
    # make grade bands
    grade_rows = [
        {"v_label": "I don't boulder", "v_number": None, "grade_band": "Non-Boulderer", "band_order": 0}
    ]
    for v in range(15):
        if v <= 3:
            band, order = "V0-V3", 1
        elif v <= 6:
            band, order = "V4-V6", 2
        elif v <= 9:
            band, order = "V7-V9", 3
        else:
            band, order = "V10+", 4
        grade_rows.append({"v_label": f"V{v}", "v_number": v, "grade_band": band, "band_order": order})

    pd.DataFrame(grade_rows).to_sql("dim_grade", conn, if_exists="append", index=False)

def populate_dim_training_band(conn, df: pd.DataFrame):
    # training and hangboard values to their bands
    hb_mapped = df["Hangboard Frequency per week"].apply(map_hangboard_band)
    th_mapped = df["Average hours Training for climbing per week"].apply(map_training_hours_band)

    # add bands into df
    df["hangboard_band"] = hb_mapped.apply(lambda x: x[0])
    df["hangboard_band_order"] = hb_mapped.apply(lambda x: x[1])
    df["training_hours_band"] = th_mapped.apply(lambda x: x[0])
    df["training_hours_band_order"] = th_mapped.apply(lambda x: x[1])

    # remove duplicates
    bands = df[[
        "hangboard_band", "hangboard_band_order",
        "training_hours_band", "training_hours_band_order"
    ]].drop_duplicates()

    bands.to_sql("dim_training_band", conn, if_exists="append", index=False)

def populate_dim_training_method(conn, df: pd.DataFrame) -> list[tuple[int, str, str]]:
    # rename method categories
    df = df.rename(columns={
        "Hangboard grips used": "Hangboard Grip",
        "Style of Hangboarding chosen": "Hangboard Style",
        "Endurance training": "Endurance",
        "Type of Strength training": "Strength",
    })

    ignored_values = {
        "",
        "i don't hangboard",
        "i don't train for endurance",
        "no other strength training",
    }

    # create dim_training_method and bridge table
    method_records = []
    bridge_raw = []
    for category in ["Hangboard Grip", "Hangboard Style", "Endurance", "Strength"]:
        # split multi-select answers into multiple rows
        exploded = (
            df[["response_key", category]]
            .dropna(subset=[category])
            .assign(method_name=lambda d: d[category].str.split(","))
            .explode("method_name")
        )
        # clean and filter
        exploded["method_name"] = exploded["method_name"].str.strip()
        exploded = exploded[~exploded["method_name"].str.lower().isin(ignored_values)]

        # add in records to be put into table
        for method_name in exploded["method_name"].unique():
            method_records.append({"method_category": category, "method_name": method_name})

        # bridge rows to be used later in bridge table creation
        for row in exploded[["response_key", "method_name"]].itertuples(index=False):
            bridge_raw.append((row.response_key, category, row.method_name))

    pd.DataFrame(method_records).drop_duplicates().to_sql(
        "dim_training_method", conn, if_exists="append", index=False
    )

    return bridge_raw

def populate_bridge_training_method(conn, df: pd.DataFrame):
    return

def populate_fact(conn, df: pd.DataFrame):
    return

def run_etl():
    xls = pd.ExcelFile(EXCEL_PATH)
    df = pd.read_excel(EXCEL_PATH, sheet_name=xls.sheet_names[0])
    df.columns = df.columns.str.strip()
    df["response_key"] = range(1, len(df) + 1)
    
    with engine.begin() as conn:
        # clear existing data
        conn.execute(text("""
            TRUNCATE TABLE bridge_training_method, fact_survey_response,
            dim_training_method, dim_training_band, dim_grade, dim_climber_profile
            RESTART IDENTITY CASCADE;
        """))

        # populate tables


if __name__ == "__main__":
    run_etl()