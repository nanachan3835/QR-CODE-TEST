# history_manager.py
import csv
from datetime import datetime

class HistoryManager:
    def __init__(self):
        # Sử dụng set để tự động xử lý các mã QR bị trùng lặp
        self.scanned_codes = set()

    def add_entry(self, code_text):
        """ Thêm một mã mới vào lịch sử. Trả về True nếu là mã mới, False nếu đã tồn tại. """
        if code_text not in self.scanned_codes:
            self.scanned_codes.add(code_text)
            return True
        return False

    def export_to_csv(self, filename="scan_history.csv"):
        """ Xuất toàn bộ lịch sử ra file CSV với timestamp. """
        if not self.scanned_codes:
            print("Lịch sử trống, không có gì để xuất.")
            return

        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                # Viết header
                writer.writerow(['Timestamp', 'Scanned Data'])
                # Viết dữ liệu
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                for code in sorted(list(self.scanned_codes)): # Sắp xếp để file có thứ tự
                    writer.writerow([timestamp, code])
            print(f"Đã xuất lịch sử thành công vào file: {filename}")
        except Exception as e:
            print(f"Lỗi khi xuất file CSV: {e}")