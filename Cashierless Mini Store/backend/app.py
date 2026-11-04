from flask import Flask, render_template, request, redirect, url_for, session, Response, jsonify
import sqlite3
import cv2
import numpy as np
from pathlib import Path
from datetime import datetime
import time, uuid

from database import init_db, get_db
from detection import ProductDetector, generate_frames
from basket import basket_bp
from checkout import checkout_bp
from admin import admin_bp

app = Flask(__name__, template_folder='../templates', static_folder='../static')
# Session chalane ke liye secret key zaroori hai
app.secret_key = 'smart_store_secret_key'

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "store.db"

# Laptop ka default webcam initialize karein
camera = cv2.VideoCapture(0)
detector = ProductDetector()

for bp in (basket_bp, checkout_bp, admin_bp):
    app.register_blueprint(bp)

def customer_required(f):
    from functools import wraps
    @wraps(f)
    def wrapper(*a, **kw):
        return f(*a, **kw) if session.get("sid") else redirect(url_for("login"))
    return wrapper

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form.get("name", "").strip() or "Guest"
        sid = uuid.uuid4().hex[:8]
        with get_db() as db:
            db.execute("INSERT INTO sessions(id, customer, created) VALUES(?,?,?)", (sid, name, time.time()))
        session.update(sid=sid, customer=name)
        return redirect(url_for("customer"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("sid", None); session.pop("customer", None)
    return redirect(url_for("index"))

@app.route("/customer")
@customer_required
def customer():
    return render_template("customer.html")

@app.route("/basket")
@customer_required
def basket_page():
    return render_template("basket.html")

@app.route("/checkout")
@customer_required
def checkout_page():
    return render_template("checkout.html")

@app.route("/video_feed")
def video_feed():
    return Response(generate_frames(camera, detector),
                    mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/api/detection/latest")
def detection_latest():
    return jsonify(detector.latest())

if __name__ == "__main__":
    init_db()
    app.run(debug=False, threaded=True)
