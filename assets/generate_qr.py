# generate_qr.py
import qrcode
import json
import os

# Tên file cấu hình, phải khớp với file bạn đã tạo
CONFIG_FILE = 'json_structure.config'
OUTPUT_FILENAME = 'generated_qr.png'

def load_structure_config():
    """Tải cấu trúc yêu cầu từ file config."""
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)
            return config
    except FileNotFoundError:
        print(f"LỖI: Không tìm thấy file cấu hình '{CONFIG_FILE}'. Hãy chắc chắn file này tồn tại.")
        return None
    except json.JSONDecodeError:
        print(f"LỖI: File cấu hình '{CONFIG_FILE}' không phải là file JSON hợp lệ.")
        return None

def collect_data_from_user(config):
    """Thu thập dữ liệu từ người dùng dựa trên cấu trúc đã cho."""
    print("--- Vui lòng nhập thông tin bệnh nhân để tạo mã QR ---")
    
    qr_data = {}
    
    # Lấy các trường ở cấp đầu tiên (ví dụ: ten_benh_nhan)
    for key in config.get("required_keys", []):
        if key == "benh_an_huyet_ap": # Bỏ qua trường lồng nhau để xử lý riêng
            continue
        qr_data[key] = input(f"Nhập {key.replace('_', ' ')}: ")

    # Xử lý riêng cho bệnh án huyết áp (trường hợp lồng nhau)
    bp_data = {}
    if "benh_an_huyet_ap" in config.get("required_keys", []):
        print("\n--- Nhập thông tin bệnh án huyết áp ---")
        for key in config.get("nested_blood_pressure_keys", []):
            bp_data[key] = input(f"Nhập {key.replace('_', ' ')}: ")
        qr_data["benh_an_huyet_ap"] = bp_data

    return qr_data

def create_qr_code(data):
    """Tạo và lưu ảnh mã QR từ dữ liệu đã cho."""
    try:
        # Chuyển đổi dictionary thành một chuỗi JSON
        # ensure_ascii=False là rất quan trọng để hiển thị đúng tiếng Việt
        json_string = json.dumps(data, indent=2, ensure_ascii=False)
        
        print("\n--- Dữ liệu sẽ được mã hóa vào QR ---")
        print(json_string)
        print("---------------------------------------")

        # Cấu hình cho mã QR
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(json_string)
        qr.make(fit=True)

        # Tạo ảnh từ đối tượng QR
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Lưu file ảnh
        img.save(OUTPUT_FILENAME)

        print(f"\nThành công! Đã tạo mã QR và lưu vào file: {os.path.abspath(OUTPUT_FILENAME)}")

    except Exception as e:
        print(f"\nĐã xảy ra lỗi khi tạo mã QR: {e}")


if __name__ == "__main__":
    # 1. Tải cấu trúc
    structure_config = load_structure_config()
    
    if structure_config:
        # 2. Thu thập dữ liệu
        user_data = collect_data_from_user(structure_config)
        
        # 3. Tạo mã QR
        create_qr_code(user_data)