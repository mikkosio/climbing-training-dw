# Climbing Training Data Warehouse (`climbing-training-dw`)

A PostgreSQL star-schema data warehouse, Python ETL pipeline, OLAP query suite, and natural-language SQL assistant built on the *Climbharder* training survey dataset (`675` responses). The warehouse analyzes how weekly climbing/training volume, hangboard frequency, specific training protocols, and climbing experience relate to bouldering V-grade progression.

## Project Structure

```text
climbing-training-dw/
├── charts/                                   # Exported Matplotlib visualizations
│   ├── q1_hours_by_grade.png
│   ├── q2_hangboard_training_heatmap.png
│   ├── q3_training_methods.png
│   └── q4_experience_distribution.png
├── data/
│   └── Climbharder #V3 (Responses).xlsx      # Raw survey dataset
├── sql/
│   ├── schema.sql                            # Star schema DDL (fact, dimensions, bridge table)
│   └── queries/
│       ├── 01_climbing_vs_training_hours.sql
│       ├── 02_hangboard_training_volume_cube.sql
│       ├── 03_training_methods_by_grade.sql
│       └── 04_experience_by_grade.sql
├── src/
│   ├── db.py                                 # SQLAlchemy PostgreSQL db engine setup
│   ├── etl_helpers.py                        # Unit cleaning and band-mapping functions
│   ├── etl.py                                # ETL pipeline (Excel -> PostgreSQL)
│   ├── plot.py                               # Generates all analytical charts in charts/
│   └── gemini.py                             # Interactive Text-to-SQL CLI assistant
├── .env                                      # Local DB credentials and GEMINI_API_KEY (gitignored)
└── README.md
```

## Star Schema Overview

* **`fact_survey_response`**: One row per survey respondent (`675` rows) containing numeric training/climbing volume metrics, strength/anthropometric measures, and role-playing foreign keys (`grade_ever_key`, `grade_recent_key`, `grade_send_key`).
* **`dim_climber_profile`**: Respondent demographics (`sex`, `location`) and ordered experience brackets (`experience_band`, `experience_order`).
* **`dim_grade`**: V-grades (`V0`–`V14` + non-boulderers) grouped into four ordered tiers (`V0-V3`, `V4-V6`, `V7-V9`, `V10+`).
* **`dim_training_band`**: Pre-bucketed `hangboard_band` and `training_hours_band` combinations with explicit sort-order columns for OLAP `CUBE` queries.
* **`dim_training_method` & `bridge_training_method`**: Normalizes many-to-many multi-select responses across `Hangboard Grip`, `Hangboard Style`, `Endurance`, and `Strength`.

## Setup & Usage

1. **Configure Environment Variables**
   Create a `.env` file in the project root:
   ```env
   DB_USER=postgres
   DB_PASSWORD=your_password
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=climbing_dw
   GEMINI_API_KEY=your_api_key
   ```

2. **Install Dependencies**
   ```bash
   pip install pandas openpyxl sqlalchemy psycopg2-binary python-dotenv matplotlib seaborn google-genai
   ```

3. **Initialize Schema & Run ETL**
   ```bash
   psql -U postgres -d climbing_dw -f sql/schema.sql
   python src/etl.py
   ```

4. **Generate Visualizations**
   ```bash
   python src/plot.py
   ```

5. **Run Interactive Text-to-SQL Assistant (Optional)**
   ```bash
   python src/gemini.py
   ```

## Key Findings

* **Volume & Structured Training (`01`):** Total weekly volume nearly doubles from `7.3 hrs/wk` (`29.3%` off-wall training) at `V0–V3` to `13.7 hrs/wk` (`31.9%` training) at `V10+`.
* **Hangboard Sweet Spot (`02`):** Mean consistent send grade peaks at **1–2x/wk hangboarding + 4–6 hrs/wk training** (`V5.76`), with diminishing returns at `3+x/wk`.
* **Method Specialization (`03`):** Higher grade tiers shift from route laps and repeaters toward **Half Crimp** (`87.5%` at `V10+`), **Max Weight** (`75.0%`), **One-Arm Hangs** (`50.0%`), and **4x4** intervals (`37.5%`).
* **Climbing Experience (`04`):** Experience shifts strongly toward higher tiers. `81.8%` of `V0–V3` climbers have `≤3 yrs` of experience, whereas `87.5%` of `V10+` climbers have `6+ yrs` (`62.5%` with `10+ yrs`). Meanwhile, `25.7%` of `V4–V6` climbers have `6+ yrs`, showing that time climbing alone does not guarantee progression past intermediate grades.
