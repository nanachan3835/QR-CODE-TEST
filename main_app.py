# main_app.py
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.core.audio import SoundLoader
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.properties import ObjectProperty
import os
import json
import cv2 # Thêm import OpenCV

# Import các module đã tạo
from camera_scanner import CameraScanner
from history_manager import HistoryManager
from qr_validator import QRValidator
from decoder import decode_frame

# Lớp này sẽ xử lý logic chung để tránh lặp code
class SharedLogic:
    def __init__(self):
        self.history = HistoryManager()
        self.validator = QRValidator(config_file='json_structure.config')
        self.sound = SoundLoader.load(os.path.join("assets", "beep.mp3"))

    def process_qr_code(self, code_text):
        """
        Xác thực và xử lý một mã QR.
        Đây là hàm logic chung dùng cho cả camera và file ảnh.
        """
        is_valid, data_or_error = self.validator.validate_qr_data(code_text)
        if is_valid:
            print("✅ qr read success")
            print(json.dumps(data_or_error, indent=2, ensure_ascii=False))
            if self.history.add_entry(code_text):
                if self.sound:
                    self.sound.play()
        else:
            print(f"❌ try again. Lý do: {data_or_error}")

# Màn hình chính với các nút lựa chọn
class MenuScreen(Screen):
    pass # Giao diện sẽ được định nghĩa trong file .kv (xem Bước 3)

# Màn hình quét camera
class ScannerScreen(Screen):
    def __init__(self, shared_logic, **kwargs):
        super().__init__(**kwargs)
        self.shared_logic = shared_logic
        self.scanner = CameraScanner(callback=self.on_codes_detected, camera_id=0)
        self.add_widget(self.scanner)
        self.is_scanning = False

    def on_enter(self, *args):
        """Kích hoạt camera khi chuyển đến màn hình này"""
        print("Mở camera...")
        self.scanner.start_scan()
        self.is_scanning = True

    def on_leave(self, *args):
        """Tạm dừng camera khi rời khỏi màn hình này để tiết kiệm tài nguyên"""
        print("Tạm dừng camera...")
        self.scanner.stop_scan()
        self.is_scanning = False

    def on_codes_detected(self, codes):
        if self.is_scanning:
            for code in codes:
                self.shared_logic.process_qr_code(code)

class MainApp(App):
    def build(self):
        # Khởi tạo logic dùng chung
        self.shared_logic = SharedLogic()

        # Tạo trình quản lý màn hình
        sm = ScreenManager()
        menu_screen = MenuScreen(name='menu')
        scanner_screen = ScannerScreen(name='scanner', shared_logic=self.shared_logic)
        sm.add_widget(menu_screen)
        sm.add_widget(scanner_screen)
        return sm

    def open_file_chooser(self):
        """Mở popup để chọn file ảnh"""
        content = BoxLayout(orientation='vertical')
        filechooser = FileChooserListView(path=os.path.expanduser("~")) # Bắt đầu từ thư mục home
        content.add_widget(filechooser)

        btn_box = BoxLayout(size_hint_y=None, height=44)
        btn_load = Button(text="Chọn file này")
        btn_box.add_widget(btn_load)
        content.add_widget(btn_box)

        popup = Popup(title="Chọn ảnh QR Code", content=content, size_hint=(0.9, 0.9))
        btn_load.bind(on_press=lambda x: self.load_qr_from_image(filechooser.selection, popup))
        popup.open()

    def load_qr_from_image(self, selection, popup):
        if not selection:
            popup.dismiss()
            return

        filepath = selection[0]
        print(f"Đang đọc file ảnh: {filepath}")

        # Đọc ảnh bằng OpenCV
        image = cv2.imread(filepath)
        if image is None:
            print(f"Không thể đọc được file ảnh: {filepath}")
            popup.dismiss()
            return

        # Giải mã QR từ ảnh
        codes = decode_frame(image)
        if not codes:
            print("ℹKhông tìm thấy mã QR nào trong ảnh được chọn.")
        else:
            for code in codes:
                self.shared_logic.process_qr_code(code)

        popup.dismiss()
    
    def on_stop(self):
        """Đảm bảo camera được giải phóng hoàn toàn khi đóng app"""
        print("Đóng ứng dụng và giải phóng camera...")
        scanner_screen = self.root.get_screen('scanner')
        if scanner_screen.scanner.capture.isOpened():
            scanner_screen.scanner.stop_scan() # Dừng clock
            scanner_screen.scanner.capture.release() # Giải phóng camera


if __name__ == '__main__':
    MainApp().run()