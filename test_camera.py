import threading
import time

import cv2
import numpy as np
import requests

ROBOT_IP = "192.168.1.10"
URL = f"http://{ROBOT_IP}:4242/current.jpg?type=color"  # use the exact URL you verified


class WristCamera:
    """Fetches images from the robot in a background thread and keeps the latest one."""

    def __init__(self, url=URL):
        self.url = url
        self.session = requests.Session()
        self._frame = None
        self._lock = threading.Lock()
        self._running = False
        self._thread = None

    def _loop(self):
        while self._running:
            try:
                r = self.session.get(self.url, timeout=2)
                r.raise_for_status()
                img = cv2.imdecode(np.frombuffer(r.content, np.uint8), cv2.IMREAD_COLOR)
                if img is not None:
                    with self._lock:
                        self._frame = img
            except requests.RequestException as e:
                print("Camera fetch failed:", e)
                time.sleep(0.5)

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self

    def read(self):
        with self._lock:
            return None if self._frame is None else self._frame.copy()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)


if __name__ == "__main__":
    cam = WristCamera().start()
    try:
        while True:
            frame = cam.read()
            if frame is not None:
                cv2.imshow("UR7e wrist camera", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cam.stop()
        cv2.destroyAllWindows()
