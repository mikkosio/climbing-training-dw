import os
import re
import pandas as pd
from dotenv import load_dotenv
from pathlib import Path
from sqlalchemy import text
from google import genai
from google.genai import types
from google.genai.errors import APIError

from db import engine

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_TIMEOUTS = [
    ("gemini-4-hydrogen", 45_000),
    ("gemini-3.6-flash", 25_000),
    ("gemini-3.5-flash-lite", 15_000), 
]

BASE_DIR = Path(__file__).resolve().parent.parent

SCHEMA_CONTEXT = f"""
{(BASE_DIR / "sql" / "schema.sql").read_text(encoding="utf-8")}

Domain & Ordering Notes:
- Always order individual grades (v_label) by v_number ASC NULLS FIRST (or grade_band_order, v_number) — NEVER sort v_label alphabetically.
- Always order grade_band by grade_band_order, experience_band by experience_order, hangboard_band by hangboard_band_order, and training_hours_band by training_hours_band_order.
- dim_training_method.method_category values are: 'Hangboard Grip', 'Hangboard Style', 'Endurance', 'Strength'.
- Non-boulderers in dim_grade have v_number = NULL and grade_band_order = 0.
"""

SQL_SYSTEM_PROMPT = f"""
You are a PostgreSQL expert. Convert the user's question into a single valid, read-only SELECT query.
Rules:
- Return ONLY raw SQL (no markdown fences, no explanations).
- Only generate SELECT or WITH statements.
- Use exact column names from the DDL below.
- When joining bridge_training_method, avoid double-counting fact_survey_response rows when computing averages or counts.

{SCHEMA_CONTEXT}
"""

ANSWER_SYSTEM_PROMPT = (
    "You are a concise data analyst explaining query results from a climbing training survey database. "
    "Answer the user's question clearly in 2-4 sentences using the provided SQL results. "
    "Include specific numbers from the table and do not mention SQL syntax."
)

def clean_sql(raw_text: str) -> str:
    cleaned = re.sub(r"^```(?:sql)?\s*|\s*```$", "", raw_text.strip(), flags=re.IGNORECASE)
    return cleaned.strip().rstrip(";") + ";"

def call_gemini(prompt: str, system_instruction: str, temperature: float = 0.0) -> tuple[str, str]:
    last_error = None
    for model_name, timeout_ms in MODEL_TIMEOUTS:
        print(f"Trying {model_name} for {timeout_ms / 1000}s... (Stronger models take longer)")
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                    http_options=types.HttpOptions(timeout=timeout_ms)
                ),
            )
            return response.text.strip(), model_name
        except APIError as e:
            # fallback on other models on error
            if getattr(e, "code", None) in (429, 500, 502, 503, 504):
                print(f"[{model_name}] skipped (HTTP {e.code} - {e.status}): {e.message} - trying next model...")
                last_error = e
                continue
            raise
    raise RuntimeError(f"All models failed. Last error: {last_error}")

def ask_db(question: str, max_sql_retries: int = 1) -> None:
    prompt = f"Question: {question}"
    df = None

    # attempt to generate sql query
    for attempt in range(max_sql_retries + 1):
        # generate sql query through gemini api call and clean
        raw_sql, used_model = call_gemini(prompt, SQL_SYSTEM_PROMPT, temperature=0.0)
        sql = clean_sql(raw_sql)
        print(f"\n[Generated SQL via {used_model} (Attempt {attempt + 1})]:\n{sql}\n")

        # only allow read queries
        if not sql.lstrip().upper().startswith(("SELECT", "WITH")):
            raise ValueError(f"Blocked non-SELECT query: {sql}")

        # run generated query against db
        try:
            with engine.connect() as conn:
                df = pd.read_sql(text(sql), conn)
            break
        except Exception as e:
            # retry on sql error
            print(f"[PostgreSQL Error]: {e}")
            if attempt == max_sql_retries:
                raise
            prompt = (
                f"Question: {question}\n"
                f"Your previous SQL failed:\n{sql}\n"
                f"PostgreSQL error:\n{e}\n"
                "Fix the SQL query and return ONLY valid PostgreSQL."
            )

    # display sql query results
    print("[Query Results]:")
    if df.empty:
        print("(No rows returned)")
        table_text = "No rows returned."
    else:
        print(df.to_string(index=False))
        # Cap rows sent to LLM if a query returns a huge table
        table_text = df.head(30).to_string(index=False)

    # answer user question through gemini api call using sql query results
    summary_prompt = f"User Question: {question}\n\nQuery Results:\n{table_text}"
    english_answer, _ = call_gemini(summary_prompt, ANSWER_SYSTEM_PROMPT, temperature=0.3) # temp 0.3 for less rigid and more flexible answers
    print(f"\n[Answer]:\n{english_answer}\n")


if __name__ == "__main__":
    print("Connected to climbing_dw! Type your question below (or 'exit' to quit).")
    while True:
        try:
            q = input("\nQuestion > ").strip()
            if not q:
                continue
            if q.lower() in {"exit", "quit", "q"}:
                print("Goodbye!")
                break
            ask_db(q)
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"[Error]: {e}")
