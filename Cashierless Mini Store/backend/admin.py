"""Admin: login, product management (upsert), live statistics."""
from functools import wraps
from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash
from database import get_db

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

def admin_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if not session.get("admin"):
            if request.path.startswith("/admin/api"):
                return jsonify(error="Unauthorized"), 401
            return redirect(url_for("admin.login"))
        return f(*a, **kw)
    return wrapper

@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        with get_db() as db:
            row = db.execute("SELECT * FROM admins WHERE username=?",
                             (request.form.get("username", ""),)).fetchone()
        if row and check_password_hash(row["pw_hash"], request.form.get("password", "")):
            session["admin"] = row["username"]
            return redirect(url_for("admin.dashboard"))
        error = "Invalid username or password"
    return render_template("admin_login.html", error=error)

@admin_bp.get("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("admin.login"))

@admin_bp.get("/")
@admin_required
def dashboard():
    return render_template("dashboard.html")

@admin_bp.get("/api/products")
@admin_required
def products():
    with get_db() as db:
        return jsonify([dict(r) for r in db.execute("SELECT * FROM products ORDER BY name")])

@admin_bp.post("/api/products")
@admin_required
def save_product():
    d = request.get_json(force=True)
    try:
        row = (d["tag"].strip(), d["name"].strip(), float(d["price"]), int(d["stock"]))
        if not row[0] or not row[1] or row[2] < 0 or row[3] < 0:
            raise ValueError
    except (KeyError, ValueError):
        return jsonify(error="Invalid product data"), 400
    with get_db() as db:
        db.execute("""INSERT INTO products VALUES(?,?,?,?) ON CONFLICT(tag) DO UPDATE SET
                      name=excluded.name, price=excluded.price, stock=excluded.stock""", row)
    return jsonify(ok=True)

@admin_bp.delete("/api/products/<tag>")
@admin_required
def delete_product(tag):
    with get_db() as db:
        db.execute("DELETE FROM products WHERE tag=?", (tag,))
    return jsonify(ok=True)

@admin_bp.get("/api/stats")
@admin_required
def stats():
    with get_db() as db:
        q = lambda sql: [dict(r) for r in db.execute(sql)]
        s = db.execute("SELECT COUNT(*) n, COALESCE(SUM(total),0) rev FROM sales").fetchone()
        return jsonify(orders=s["n"], revenue=round(s["rev"], 2),
            low_stock=q("SELECT name, stock FROM products WHERE stock<=5 ORDER BY stock"),
            top=q("SELECT name, SUM(qty) sold FROM sale_items GROUP BY tag ORDER BY sold DESC LIMIT 5"),
            recent=q("SELECT id, customer, total, datetime(ts,'unixepoch','localtime') ts FROM sales ORDER BY ts DESC LIMIT 8"))
