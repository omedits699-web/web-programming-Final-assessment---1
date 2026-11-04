# Cashierless Mini Store
Flask + SQLite + OpenCV (QR-tagged products) with optional RFID.

## Run
    pip install -r requirements.txt
    python backend/app.py        # http://127.0.0.1:5000
Admin: `/admin/` → `admin` / `admin123` (change it!)

## Products
Make a QR code for each product whose text equals its tag (P001 Cola, P002 Chips, P003 Biscuits, P004 Juice).
Show it to the webcam: stable for 4 frames → added once; remove it from view to re-arm.

## Test camera
    python backend/test_camera.py
