"""Atomic checkout: stock deduction, sale record and receipt in ONE transaction."""
import time
from flask import Blueprint, jsonify, session
from database import get_db
from basket import basket_view, current_sid

checkout_bp = Blueprint("checkout", __name__, url_prefix="/api/checkout")

@checkout_bp.post("")
def pay():
    sid = current_sid()
    view = basket_view(sid) if sid else {"items": []}
    if not view["items"]:
        return jsonify(error="Basket is empty"), 400
    try:
        with get_db() as db:
            db.execute("BEGIN IMMEDIATE")
            for i in view["items"]:
                ok = db.execute("UPDATE products SET stock=stock-? WHERE tag=? AND stock>=?",
                                (i["qty"], i["tag"], i["qty"])).rowcount
                if not ok:
                    raise ValueError(f"Out of stock: {i['name']}")
            customer = session.get("customer", "Guest")
            sale = db.execute("INSERT INTO sales(session,customer,total,ts) VALUES(?,?,?,?)",
                              (sid, customer, view["total"], time.time())).lastrowid
            db.executemany("INSERT INTO sale_items VALUES(?,?,?,?,?)",
                           [(sale, i["tag"], i["name"], i["qty"], i["price"]) for i in view["items"]])
            db.execute("DELETE FROM basket WHERE session=?", (sid,))
            db.execute("UPDATE sessions SET status='closed' WHERE id=?", (sid,))
    except ValueError as e:                      # rollback already done by get_db
        return jsonify(error=str(e)), 409
    session.pop("sid", None)
    return jsonify(receipt={"sale": sale, "customer": customer,
                            "time": time.strftime("%d %b %Y, %H:%M"), **view})
