import os
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

load_dotenv()

def get_engine():
    url_object = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 5432)),
        database=os.getenv("DB_NAME"),
    )
    return create_engine(url_object)

engine = get_engine()
