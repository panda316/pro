import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

PG_USER = "postgres"
PG_PASSWORD = "123"
PG_HOST = "localhost"
PG_PORT = "5432"
DB_NAME = "armwrestling_db"


def create_database():
    conn = psycopg2.connect(
        dbname="postgres", user=PG_USER,
        password=PG_PASSWORD, host=PG_HOST, port=PG_PORT,
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,))
    if not cur.fetchone():
        cur.execute(f"CREATE DATABASE {DB_NAME}")
    cur.close()
    conn.close()


def get_connection():
    return psycopg2.connect(
        dbname=DB_NAME, user=PG_USER,
        password=PG_PASSWORD, host=PG_HOST, port=PG_PORT,
    )


def create_tables():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        "id SERIAL PRIMARY KEY, login TEXT UNIQUE, "
        "password TEXT, role TEXT)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS wrestlers ("
        "id SERIAL PRIMARY KEY, name TEXT, photo TEXT, "
        "country TEXT, weight_class TEXT, hand TEXT, "
        "style TEXT, rating INTEGER, wins INTEGER, losses INTEGER)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS training_programs ("
        "id SERIAL PRIMARY KEY, title TEXT, "
        "style TEXT, description TEXT)"
    )
    cur.execute(
        "CREATE TABLE IF NOT EXISTS nutrition_plans ("
        "id SERIAL PRIMARY KEY, title TEXT, "
        "goal TEXT, description TEXT)"
    )
    cur.execute(
        "INSERT INTO users (login, password, role) "
        "VALUES ('user', '1234', 'user') "
        "ON CONFLICT (login) DO NOTHING"
    )
    cur.execute(
        "INSERT INTO users (login, password, role) "
        "VALUES ('admin', 'admin123', 'admin') "
        "ON CONFLICT (login) DO NOTHING"
    )
    conn.commit()
    cur.close()
    conn.close()


def init_db():
    create_database()
    create_tables()