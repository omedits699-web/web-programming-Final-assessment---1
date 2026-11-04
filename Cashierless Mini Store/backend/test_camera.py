"""Standalone camera + QR detection test. Press Q to quit."""
import cv2
from detection import ProductDetector

cam, det, last = cv2.VideoCapture(0), ProductDetector(), 0
while cam.isOpened():
    ok, frame = cam.read()
    if not ok: break
    cv2.imshow("Camera test (Q = quit)", det.process(frame))
    ev = det.latest()
    if ev["event"] != last:
        last = ev["event"]; print("Detected:", ev["tag"])
    if cv2.waitKey(1) & 0xFF == ord("q"): break
cam.release(); cv2.destroyAllWindows()
