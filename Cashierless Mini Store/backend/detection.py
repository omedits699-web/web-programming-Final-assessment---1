"""OpenCV product detection: QR-tagged products with a stability filter.
An event fires once per presentation (tag must be stable for N frames and
leave the view before it can fire again) -> no duplicate scans."""
import threading
import cv2

class ProductDetector:
    def __init__(self, stable_frames=4, miss_tolerance=6):
        self.qr = cv2.QRCodeDetector()
        self.stable_frames, self.miss_tolerance = stable_frames, miss_tolerance
        self._cand, self._count, self._miss = None, 0, 0
        self._armed = True
        self.event_id, self.last_tag = 0, None
        self.lock = threading.Lock()

    def process(self, frame):
        data, pts, _ = self.qr.detectAndDecode(frame)
        if data and pts is not None:
            self._miss = 0
            box = pts.astype(int).reshape(-1, 2)
            cv2.polylines(frame, [box], True, (0, 220, 0), 3)
            cv2.putText(frame, data, tuple(box[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 220, 0), 2)
            self._count = self._count + 1 if data == self._cand else 1
            self._cand = data
            if self._count >= self.stable_frames and self._armed:
                with self.lock:
                    self.event_id += 1
                    self.last_tag = data
                self._armed = False
        else:
            self._miss += 1
            if self._miss > self.miss_tolerance:          # tag left the view -> re-arm
                self._cand, self._count, self._armed = None, 0, True
        return frame

    def latest(self):
        with self.lock:
            return {"event": self.event_id, "tag": self.last_tag}

def generate_frames(camera, detector):
    """MJPEG generator for the /video_feed route."""
    while True:
        ok, frame = camera.read()
        if not ok:
            break
        ok, buf = cv2.imencode(".jpg", detector.process(frame))
        if ok:
            yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buf.tobytes() + b"\r\n"
