from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from db import get_connection, init_db
app = FastAPI()
init_db()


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


def check_admin(user_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT role FROM users WHERE id = %s", (user_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if not row:
        raise HTTPException(404, "User not found")
    if row[0] != "admin":
        raise HTTPException(403, "Only admin can make changes")


@app.post("/login")
def login(login: str, password: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, login, role FROM users WHERE login=%s AND password=%s", (login, password))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if not row:
        raise HTTPException(401, "Wrong login or password")
    return {"id": row[0], "login": row[1], "role": row[2]}


@app.get("/wrestlers")
def get_wrestlers(limit: int = 5):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, name, photo, country, weight_class, hand, style, rating, wins, losses "
        "FROM wrestlers ORDER BY rating DESC LIMIT %s",
        (limit,),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [
        {
            "id": r[0], "name": r[1], "photo": r[2], "country": r[3], "weight_class": r[4],
            "hand": r[5], "style": r[6], "rating": r[7], "wins": r[8], "losses": r[9],
        }
        for r in rows
    ]


@app.post("/wrestlers")
def add_wrestler(user_id: int, w: WrestlerIn):
    check_admin(user_id)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO wrestlers (name, photo, country, weight_class, hand, style, rating, wins, losses) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id",
        (w.name, w.photo, w.country, w.weight_class, w.hand, w.style, w.rating, w.wins, w.losses),
    )
    wid = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": wid, **w.model_dump()}
