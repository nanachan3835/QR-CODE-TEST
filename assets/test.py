# main.py
# File chính để chạy ứng dụng và xử lý logic

import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.camera import Camera
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.clock import Clock
from kivy.graphics.texture import Texture
from kivy.lang import Builder

# Thư viện để giải mã QR code và barcode
from pyzbar import pyzbar
from PIL import Image

# Tải file thiết kế giao diện .kv
# Kivy sẽ tự động tải file scanner.kv nếu tên file trùng với tên class App (ScannerApp -> scanner.kv)
Builder.load_file('scanner.kv')

class QRCodeScanner(BoxLayout):
    """
    Widget chính chứa Camera và các thành phần giao diện khác.
    Logic quét và giải mã được xử lý ở đây.
    """
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.scan_event = None
        self.is_scanning = False

    def toggle_scan(self):
        """
        Bật/tắt chế độ quét mã.
        """
        if self.is_scanning:
            # Nếu đang quét -> Dừng lại
            self.stop_scan()
        else:
            # Nếu đang dừng -> Bắt đầu quét
            self.start_scan()

    def start_scan(self):
        """
        Bắt đầu quá trình quét. Kích hoạt camera và bộ đếm thời gian.
        """
        self.is_scanning = True
        self.ids.scan_button.text = 'Dừng quét'
        self.ids.camera.play = True
        # Lên lịch cho hàm decode_qr_from_texture chạy 20 lần mỗi giây (1.0 / 20.0)
        # Việc này giúp giảm tải CPU so với việc quét mỗi khung hình
        self.scan_event = Clock.schedule_interval(self.decode_qr_from_texture, 1.0 / 20.0)
        self.ids.result_label.text = "Đang quét... Hướng camera vào mã"

    def stop_scan(self):
        """
        Dừng quá trình quét.
        """
        self.is_scanning = False
        self.ids.scan_button.text = 'Bắt đầu quét'
        self.ids.camera.play = False
        if self.scan_event:
            self.scan_event.cancel()
            self.scan_event = None
        self.ids.result_label.text = "Đã dừng. Nhấn nút để quét lại."


    def decode_qr_from_texture(self, dt):
        """
        Hàm được gọi định kỳ để lấy khung hình từ camera,
        chuyển đổi và dùng pyzbar để giải mã.
        """
        camera_texture = self.ids.camera.texture
        if not camera_texture:
            return

        # Lấy kích thước và dữ liệu pixel từ texture của camera
        size = camera_texture.size
        pixels = camera_texture.pixels

        # Tạo ảnh từ dữ liệu pixel bằng thư viện Pillow (PIL)
        # Kivy camera texture thường có định dạng 'rgba'
        pil_image = Image.frombytes(mode='rgba', size=size, data=pixels)

        # Dùng pyzbar để tìm và giải mã các mã trong ảnh
        # Chuyển sang ảnh xám để tăng hiệu quả
        decoded_objects = pyzbar.decode(pil_image.convert('L'))

        if decoded_objects:
            # Nếu tìm thấy mã
            for obj in decoded_objects:
                # Lấy dữ liệu và loại mã
                result_data = obj.data.decode('utf-8')
                result_type = obj.type
                
                # Cập nhật giao diện với kết quả
                self.ids.result_label.text = f"Loại: {result_type}\nNội dung: {result_data}"
                
                # Dừng quét sau khi tìm thấy kết quả đầu tiên
                self.stop_scan()
                break # Thoát khỏi vòng lặp

class ScannerApp(App):
    """
    Lớp ứng dụng chính của Kivy.
    """
    def build(self):
        # Yêu cầu quyền sử dụng camera khi chạy trên Android
        try:
            from android.permissions import request_permissions, Permission # type: ignore
            request_permissions([Permission.CAMERA])
        except ImportError:
            # Bỏ qua nếu không chạy trên Android
            print("Không phải môi trường Android, bỏ qua yêu cầu quyền Camera.")
            pass
        
        return QRCodeScanner()

    def on_stop(self):
        # Đảm bảo camera được giải phóng khi đóng ứng dụng
        if self.root and self.root.is_scanning:
            self.root.stop_scan()

# Chạy ứng dụng
if __name__ == '__main__':
    ScannerApp().run()