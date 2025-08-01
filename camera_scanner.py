# camera_scanner.py
from kivy.uix.image import Image
from kivy.clock import Clock
from kivy.graphics.texture import Texture
import cv2
from decoder import decode_frame

class CameraScanner(Image):
    def __init__(self, callback, camera_id=0, **kwargs):
        super().__init__(**kwargs)
        self.callback = callback
        self.camera_id = camera_id
        self.capture = None
        self.scan_event = None

    def start_scan(self):
        """Khởi động camera và bắt đầu quét."""
        if self.capture is None:
            self.capture = cv2.VideoCapture(self.camera_id)
            if not self.capture.isOpened():
                print(f"LỖI: Không thể mở camera với ID: {self.camera_id}")
                self.capture = None
                return

        if self.scan_event is None:
            self.scan_event = Clock.schedule_interval(self.update, 1.0 / 30.0)

    def stop_scan(self):
        """Dừng quét và hủy lịch trình update."""
        if self.scan_event:
            self.scan_event.cancel()
            self.scan_event = None
    
    def update(self, dt):
        if self.capture is None or not self.capture.isOpened():
            return
            
        ret, frame = self.capture.read()
        if ret:
            codes = decode_frame(frame)
            if codes:
                self.callback(codes)

            buf = cv2.flip(frame, 0).tobytes()
            texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
            texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
            self.texture = texture