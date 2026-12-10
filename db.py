import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

load_dotenv()

PG_USER = os.getenv("PG_USER", "postgres")
PG_PASSWORD = os.getenv("PG_PASSWORD", "")
PG_HOST = os.getenv("PG_HOST", "localhost")
PG_PORT = os.getenv("PG_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "armwrestling_db")


def get_connection(dbname: str = DB_NAME):
    return psycopg2.connect(
        dbname=dbname,
        user=PG_USER,
        password=PG_PASSWORD,
        host=PG_HOST,
        port=PG_PORT,
    )


def create_database() -> None:
    conn = get_connection("postgres")
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    with conn, conn.cursor() as cur:
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,))
        if not cur.fetchone():
            cur.execute(f"CREATE DATABASE {DB_NAME}")
    conn.close()


def create_tables() -> None:
    sql = """
        CREATE TABLE IF NOT EXISTS users (id SERIAL PRIMARY KEY, login TEXT UNIQUE, password TEXT, role TEXT);
        CREATE TABLE IF NOT EXISTS wrestlers (
            id SERIAL PRIMARY KEY, name TEXT, photo TEXT, country TEXT,
            weight_class TEXT, hand TEXT, style TEXT, rating INTEGER, wins INTEGER, losses INTEGER
        );
        CREATE TABLE IF NOT EXISTS training_programs (id SERIAL PRIMARY KEY, title TEXT, style TEXT, description TEXT);
        CREATE TABLE IF NOT EXISTS nutrition_plans (id SERIAL PRIMARY KEY, title TEXT, goal TEXT, description TEXT);
        INSERT INTO users (login, password, role) VALUES ('user', '1234', 'user') ON CONFLICT (login) DO NOTHING;
        INSERT INTO users (login, password, role) VALUES ('admin', 'admin123', 'admin') ON CONFLICT (login) DO NOTHING;
    """
    conn = get_connection()
    with conn, conn.cursor() as cur:
        cur.execute(sql)
    conn.close()


def init_db() -> None:
    create_database()
    create_tables()
