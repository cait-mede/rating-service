from fastapi import FastAPI, HTTPException
from schemas import Rating
from db import init, get_db

app = FastAPI()
init()


@app.post("/ratings")
def upsert_rating(rating: Rating):
    with get_db() as db:
        db.execute("""
        INSERT INTO ratings (app_id, entity_id, user_id, rating, comment)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(app_id, entity_id, user_id)
        DO UPDATE SET
            rating=excluded.rating,
            comment=excluded.comment
        """, (rating.app_id, rating.entity_id, rating.user_id, rating.rating, rating.comment))
        db.commit()

    return {"status": "upserted"}


@app.get("/ratings")
def get_ratings(app_id: str, entity_id: str):
    with get_db() as db:
        rows = db.execute("""
        SELECT user_id, rating, comment
        FROM ratings
        WHERE app_id=? AND entity_id=?
        """, (app_id, entity_id)).fetchall()

    return {
        "app_id": app_id,
        "entity_id": entity_id,
        "ratings": rows
    }


@app.delete("/ratings")
def delete_rating(app_id: str, entity_id: str, user_id: str):
    with get_db() as db:
        cur = db.execute("""
        DELETE FROM ratings
        WHERE app_id=? AND entity_id=? AND user_id=?
        """, (app_id, entity_id, user_id))

        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Not found")

        db.commit()

    return {"status": "deleted"}
