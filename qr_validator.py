# qr_validator.py
import json

class QRValidator:
    def __init__(self, config_file):
        """
        Khởi tạo bộ xác thực bằng cách đọc file cấu hình.
        """
        self.config_file = config_file
        self.required_keys = []
        self.nested_bp_keys = []
        self._load_config()

    def _load_config(self):
        """
        Hàm nội bộ để đọc file config và lưu lại các trường bắt buộc.
        """
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                self.required_keys = config.get("required_keys", [])
                self.nested_bp_keys = config.get("nested_blood_pressure_keys", [])
                print("Đã tải cấu hình xác thực QR thành công.")
        except FileNotFoundError:
            print(f"LỖI: Không tìm thấy file cấu hình: {self.config_file}")
        except json.JSONDecodeError:
            print(f"LỖI: File cấu hình {self.config_file} không phải là file JSON hợp lệ.")
        except Exception as e:
            print(f"LỖI không xác định khi đọc file cấu hình: {e}")

    def validate_qr_data(self, qr_text):
        """
        Kiểm tra xem dữ liệu từ QR có tuân thủ cấu trúc đã định nghĩa hay không.

        Args:
            qr_text (str): Chuỗi dữ liệu thô đọc được từ mã QR.

        Returns:
            tuple: (is_valid, data_or_error_message)
                   - Nếu hợp lệ: (True, dict_data)
                   - Nếu không hợp lệ: (False, "lý do lỗi")
        """
        # 1. Kiểm tra xem có phải là JSON không
        try:
            data = json.loads(qr_text)
        except json.JSONDecodeError:
            return False, "Dữ liệu QR không có định dạng JSON."

        # 2. Kiểm tra các trường bắt buộc ở cấp đầu tiên
        for key in self.required_keys:
            if key not in data:
                return False, f"Thiếu trường bắt buộc: '{key}'."

        # 3. Kiểm tra trường 'benh_an_huyet_ap' phải là một đối tượng (dictionary)
        bp_record = data.get("benh_an_huyet_ap")
        if not isinstance(bp_record, dict):
            return False, "Trường 'benh_an_huyet_ap' phải là một đối tượng JSON."

        # 4. Kiểm tra các trường con trong 'benh_an_huyet_ap'
        for key in self.nested_bp_keys:
            if key not in bp_record:
                return False, f"Thiếu trường trong bệnh án huyết áp: '{key}'."

        # Nếu tất cả kiểm tra đều qua, dữ liệu là hợp lệ
        return True, data