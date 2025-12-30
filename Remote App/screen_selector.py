"""
Screen Region Selector - Cho phép kéo chọn vùng màn hình
"""
import tkinter as tk
from PIL import ImageGrab, ImageTk
import json
import requests


class ScreenRegionSelector:
    def __init__(self):
        self.root = None
        self.canvas = None
        self.start_x = None
        self.start_y = None
        self.rect = None
        self.screenshot = None
        self.region = None
        
    def select_region(self):
        """Mở overlay để chọn vùng màn hình"""
        # Chụp full màn hình
        self.screenshot = ImageGrab.grab()
        
        # Tạo fullscreen window
        self.root = tk.Tk()
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-alpha', 0.3)  # Semi-transparent
        self.root.attributes('-topmost', True)
        
        # Canvas để vẽ selection
        self.canvas = tk.Canvas(
            self.root, 
            cursor="cross",
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Hiển thị screenshot làm background
        photo = ImageTk.PhotoImage(self.screenshot)
        self.canvas.create_image(0, 0, image=photo, anchor=tk.NW)
        self.canvas.image = photo  # Keep reference
        
        # Text hướng dẫn
        self.canvas.create_text(
            self.screenshot.width // 2,
            30,
            text="Kéo chuột để chọn vùng màn hình cần stream. Nhấn ESC để hủy.",
            font=("Arial", 16, "bold"),
            fill="red",
            tags="instruction"
        )
        
        # Bind events
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.root.bind("<Escape>", lambda e: self.cancel())
        
        self.root.mainloop()
        
        return self.region
    
    def on_press(self, event):
        """Bắt đầu kéo"""
        self.start_x = event.x
        self.start_y = event.y
        
        # Tạo rectangle
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline="red",
            width=3,
            dash=(5, 5)
        )
    
    def on_drag(self, event):
        """Đang kéo - update rectangle"""
        if self.rect:
            # Xóa instruction text
            self.canvas.delete("instruction")
            
            # Update rectangle
            cur_x, cur_y = event.x, event.y
            self.canvas.coords(self.rect, self.start_x, self.start_y, cur_x, cur_y)
            
            # Hiển thị kích thước
            width = abs(cur_x - self.start_x)
            height = abs(cur_y - self.start_y)
            
            self.canvas.delete("size_label")
            self.canvas.create_text(
                (self.start_x + cur_x) / 2,
                (self.start_y + cur_y) / 2,
                text=f"{width} × {height}",
                font=("Arial", 14, "bold"),
                fill="yellow",
                tags="size_label"
            )
    
    def on_release(self, event):
        """Kết thúc kéo - lưu region"""
        if self.rect:
            end_x, end_y = event.x, event.y
            
            # Tính toán region (x, y, width, height)
            x = min(self.start_x, end_x)
            y = min(self.start_y, end_y)
            width = abs(end_x - self.start_x)
            height = abs(end_y - self.start_y)
            
            if width > 50 and height > 50:  # Minimum size
                self.region = {
                    'x': x,
                    'y': y,
                    'width': width,
                    'height': height
                }
                self.root.destroy()
            else:
                # Too small, cancel
                self.canvas.delete(self.rect)
                self.rect = None
    
    def cancel(self):
        """Hủy selection"""
        self.region = None
        self.root.destroy()


class StreamConfig:
    """Quản lý config cho streaming"""
    
    CONFIG_FILE = "stream_config.json"
    VPS_URL = "http://14.225.29.207:3000/api/viewer/update-config"
    
    @staticmethod
    def save_config(region, password, stream_id='default'):
        """Lưu config vùng màn hình, password, và stream_id"""
        config = {
            'region': region,
            'password': password,
            'stream_id': stream_id,
            'enabled': False  # Chưa start stream
        }
        
        with open(StreamConfig.CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
        
        # Auto-sync lên VPS
        StreamConfig.sync_to_vps(stream_id, password, region)
    
    @staticmethod
    def sync_to_vps(stream_id, password, region, enabled=False):
        """Tự động đồng bộ config lên VPS"""
        try:
            payload = {
                'stream_id': stream_id,
                'password': password,
                'region': region,
                'enabled': enabled
            }
            response = requests.post(StreamConfig.VPS_URL, json=payload, timeout=5)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    print(f"✅ Đã sync config lên VPS: {stream_id}")
                    return True
            
            print(f"⚠️ Sync VPS thất bại: {response.status_code}")
            return False
        except requests.exceptions.ConnectionError:
            print("⚠️ Không thể kết nối VPS - config chỉ được lưu cuc bộ")
            return False
        except Exception as e:
            print(f"⚠️ Lỗi sync VPS: {e}")
            return False
    
    @staticmethod
    def load_config():
        """Load config"""
        try:
            with open(StreamConfig.CONFIG_FILE, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return None
    
    @staticmethod
    def update_status(enabled):
        """Cập nhật trạng thái streaming"""
        config = StreamConfig.load_config()
        if config:
            config['enabled'] = enabled
            with open(StreamConfig.CONFIG_FILE, 'w') as f:
                json.dump(config, f, indent=2)

            # Đồng bộ trạng thái lên VPS để web biết online/offline
            try:
                StreamConfig.sync_to_vps(
                    config.get('stream_id', 'default'),
                    config.get('password', ''),
                    config.get('region'),
                    enabled
                )
            except Exception as e:
                # Không chặn luồng nếu sync lỗi; chỉ log cảnh báo
                print(f"⚠️ Lỗi đồng bộ trạng thái lên VPS: {e}")


# Test
if __name__ == '__main__':
    selector = ScreenRegionSelector()
    region = selector.select_region()
    
    if region:
        print(f"Đã chọn vùng: {region}")
        password = input("Nhập password để xem stream: ")
        StreamConfig.save_config(region, password)
        print("✅ Đã lưu config!")
    else:
        print("❌ Đã hủy")
