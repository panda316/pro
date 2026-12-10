from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from db import get_connection, init_db

app = FastAPI()
init_db()

WRESTLER_FIELDS = (
    "id", "name", "photo", "country", "weight_class",
    "hand", "style", "rating", "wins", "losses",
)


class WrestlerIn(BaseModel):
    name: str
    photo: str = ""
    country: str
    weight_class: str
    hand: str = "right"
    style: str
    rating: int = 1000
    wins: int = 0
    losses: int = 0


def check_admin(user_id: int) -> None:
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute("SELECT role FROM users WHERE id = %s", (user_id,))
        row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(404, "User not found")
    if row[0] != "admin":
        raise HTTPException(403, "Only admin can make changes")


@app.post("/login")
def login(login: str, password: str) -> dict:
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id, login, role FROM users WHERE login=%s AND password=%s",
            (login, password),
        )
        row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(401, "Wrong login or password")
    return {"id": row[0], "login": row[1], "role": row[2]}


@app.get("/wrestlers")
def get_wrestlers(limit: int = 5) -> list[dict]:
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            f"SELECT {', '.join(WRESTLER_FIELDS)} FROM wrestlers ORDER BY rating DESC LIMIT %s",
            (limit,),
        )
        rows = cur.fetchall()
    conn.close()
    return [dict(zip(WRESTLER_FIELDS, r)) for r in rows]


@app.post("/wrestlers")
def add_wrestler(user_id: int, w: WrestlerIn) -> dict:
    check_admin(user_id)
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO wrestlers (name, photo, country, weight_class, hand, style, rating, wins, losses) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id",
            (w.name, w.photo, w.country, w.weight_class, w.hand, w.style, w.rating, w.wins, w.losses),
        )
        wid = cur.fetchone()[0]
    conn.close()
    return {"id": wid, **w.model_dump()}
