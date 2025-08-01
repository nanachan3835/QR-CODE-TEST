# decoder.py
from pyzbar.pyzbar import decode
import cv2

def decode_frame(frame):
    """
    Tìm và giải mã TẤT CẢ các mã QR/barcode trong một khung hình.
    Trả về một danh sách (list) các nội dung của mã.
    """
    try:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        decoded_objects = decode(gray)
        # Trả về một danh sách chứa dữ liệu của tất cả các mã tìm được
        return [obj.data.decode("utf-8") for obj in decoded_objects]
    except Exception:
        return []