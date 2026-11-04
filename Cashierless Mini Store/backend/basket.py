"""Digital basket API with per-item cooldown and stock-aware limits."""
import time
from flask import Blueprint, jsonify, request, session
from database import get_db

basket_bp = Blueprint("basket", __name__, url_prefix="/api/basket")
COOLDOWN = 1.5                      # seconds between identical actions
_last = {}

def current_sid():
    """Browser session id, or explicit 'session' in JSON (used by RFID script)."""
    return session.get("sid") or (request.get_json(silent=True) or {}).get("session")

def basket_view(sid):
    with get_db() as db:
        rows = db.execute("""SELECT p.tag, p.name, p.price, b.qty, p.price*b.qty AS line
            FROM basket b JOIN products p USING(tag) WHERE b.session=? ORDER BY p.name""", (sid,)).fetchall()
    items = [dict(r) for r in rows]
    return {"items": items, "count": sum(i["qty"] for i in items),
            "total": round(sum(i["line"] for i in items), 2)}

def _change(delta):
    sid, tag = current_sid(), (request.get_json(silent=True) or {}).get("tag")
    if not sid or not tag:
        return jsonify(error="No active session or tag"), 400
    now, key = time.time(), (sid, tag, delta)
    if now - _last.get(key, 0) < COOLDOWN:
        return jsonify(ignored=True, **basket_view(sid))
    _last[key] = now
    with get_db() as db:
        p = db.execute("SELECT stock FROM products WHERE tag=?", (tag,)).fetchone()
        if not p:
            return jsonify(error=f"Unknown product '{tag}'"), 404
        cur = db.execute("SELECT qty FROM basket WHERE session=? AND tag=?", (sid, tag)).fetchone()
        qty = (cur["qty"] if cur else 0) + delta
        if qty > p["stock"]:
            return jsonify(error="Not enough stock"), 409
        if qty <= 0:
            db.execute("DELETE FROM basket WHERE session=? AND tag=?", (sid, tag))
        else:
            db.execute("""INSERT INTO basket VALUES(?,?,?) ON CONFLICT(session, tag)
                          DO UPDATE SET qty=excluded.qty""", (sid, tag, qty))
    return jsonify(basket_view(sid))

@basket_bp.get("")
def get_basket():
    return jsonify(basket_view(current_sid()))

@basket_bp.post("/add")
def add():
    return _change(1)

@basket_bp.post("/remove")
def remove():
    return _change(-1)
