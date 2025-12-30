"""
Remote App Integration - Thêm streaming controls vào UI
Thêm đoạn code này vào Remote.py
"""

from PyQt5 import QtWidgets

# Thêm imports vào đầu file Remote.py:
# from screen_selector import ScreenRegionSelector, StreamConfig
# from stream_manager import StreamManager

# Thêm vào class Ui_Remote, trong method setupUi(), sau phần user windows:

def add_streaming_controls(self, grid_layout, current_row):
    """
    Thêm controls cho streaming
    Gọi hàm này trong setupUi() sau khi tạo xong 12 user windows
    """
    # Stream manager
    self.stream_manager = None
    self.stream_config = None
    
    # Separator
    separator = QtWidgets.QFrame(self.centralwidget)
    separator.setFrameShape(QtWidgets.QFrame.HLine)
    separator.setFrameShadow(QtWidgets.QFrame.Sunken)
    grid_layout.addWidget(separator, current_row, 0, 1, 5)
    current_row += 1
    
    # Streaming Section Header
    stream_header = QtWidgets.QLabel("🎥 LIVE STREAMING", self.centralwidget)
    stream_header.setStyleSheet("font-size: 14pt; font-weight: bold; color: #00aaff;")
    grid_layout.addWidget(stream_header, current_row, 0, 1, 5)
    current_row += 1
    
    # Region info label
    self.region_label = QtWidgets.QLabel("Chưa chọn vùng màn hình", self.centralwidget)
    self.region_label.setStyleSheet("color: gray;")
    grid_layout.addWidget(self.region_label, current_row, 0, 1, 3)
    current_row += 1
    
    # Stream ID field
    stream_id_label = QtWidgets.QLabel("Stream ID:", self.centralwidget)
    grid_layout.addWidget(stream_id_label, current_row, 0)
    
    self.stream_id = QtWidgets.QLineEdit(self.centralwidget)
    self.stream_id.setPlaceholderText("VD: device1, camera_hcm, ...")
    grid_layout.addWidget(self.stream_id, current_row, 1, 1, 2)
    current_row += 1
    
    # Password field
    pwd_label = QtWidgets.QLabel("Stream Password:", self.centralwidget)
    grid_layout.addWidget(pwd_label, current_row, 0)
    
    self.stream_password = QtWidgets.QLineEdit(self.centralwidget)
    self.stream_password.setEchoMode(QtWidgets.QLineEdit.Password)
    self.stream_password.setPlaceholderText("Nhập password để khách xem stream")
    grid_layout.addWidget(self.stream_password, current_row, 1, 1, 2)
    current_row += 1
    
    # Buttons row
    self.btn_select_region = QtWidgets.QPushButton("📐 Chọn vùng màn hình", self.centralwidget)
    self.btn_select_region.setStyleSheet("""
        QPushButton {
            background-color: #0066cc;
            color: white;
            padding: 8px;
            border-radius: 4px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #0055aa;
        }
    """)
    self.btn_select_region.clicked.connect(self.select_screen_region)
    grid_layout.addWidget(self.btn_select_region, current_row, 0)
    
    self.btn_start_stream = QtWidgets.QPushButton("▶️ Bắt đầu Stream", self.centralwidget)
    self.btn_start_stream.setEnabled(False)
    self.btn_start_stream.setStyleSheet("""
        QPushButton {
            background-color: #00aa00;
            color: white;
            padding: 8px;
            border-radius: 4px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #008800;
        }
        QPushButton:disabled {
            background-color: #cccccc;
        }
    """)
    self.btn_start_stream.clicked.connect(self.start_streaming)
    grid_layout.addWidget(self.btn_start_stream, current_row, 1)
    
    self.btn_stop_stream = QtWidgets.QPushButton("⏹️ Dừng Stream", self.centralwidget)
    self.btn_stop_stream.setEnabled(False)
    self.btn_stop_stream.setStyleSheet("""
        QPushButton {
            background-color: #cc0000;
            color: white;
            padding: 8px;
            border-radius: 4px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #aa0000;
        }
        QPushButton:disabled {
            background-color: #cccccc;
        }
    """)
    self.btn_stop_stream.clicked.connect(self.stop_streaming)
    grid_layout.addWidget(self.btn_stop_stream, current_row, 2)
    current_row += 1
    
    # Status label
    self.stream_status = QtWidgets.QLabel("⚫ Offline", self.centralwidget)
    self.stream_status.setStyleSheet("font-size: 12pt; font-weight: bold; color: gray;")
    grid_layout.addWidget(self.stream_status, current_row, 0, 1, 3)
    current_row += 1
    
    # Load existing config if available
    self.load_stream_config()
    
    return current_row


def select_screen_region(self):
    """Mở tool chọn vùng màn hình"""
    from screen_selector import ScreenRegionSelector, StreamConfig
    
    stream_id = self.stream_id.text().strip()
    if not stream_id:
        QtWidgets.QMessageBox.warning(
            self.main_window,
            "Thiếu Stream ID",
            "Vui lòng nhập Stream ID (VD: device1, camera_hcm, ...)"
        )
        return
    
    selector = ScreenRegionSelector()
    region = selector.select_region()
    
    if region:
        password = self.stream_password.text()
        if not password:
            QtWidgets.QMessageBox.warning(
                self.main_window,
                "Thiếu Password",
                "Vui lòng nhập password trước khi chọn vùng!"
            )
            return
        
        # Save config with stream_id
        StreamConfig.save_config(region, password, stream_id)
        self.stream_config = StreamConfig.load_config()
        
        # Update UI
        self.region_label.setText(
            f"✅ Đã chọn: {region['width']}x{region['height']} @ ({region['x']}, {region['y']})"
        )
        self.region_label.setStyleSheet("color: green;")
        self.btn_start_stream.setEnabled(True)
        
        QtWidgets.QMessageBox.information(
            self.main_window,
            "Thành công",
            f"Đã lưu vùng màn hình {region['width']}x{region['height']}\n"
            f"Stream ID: {stream_id}\n"
            f"URL xem: http://your-website.com/viewer\n"
            f"Password: {password}"
        )


def start_streaming(self):
    """Bắt đầu stream"""
    from stream_manager import StreamManager
    from screen_selector import StreamConfig
    
    if not self.stream_config:
        QtWidgets.QMessageBox.warning(
            self.main_window,
            "Chưa cấu hình",
            "Vui lòng chọn vùng màn hình trước!"
        )
        return
    
    # Đọc Stream ID và Password mới nhất từ UI
    stream_id = self.stream_id.text().strip()
    password = self.stream_password.text().strip()
    
    if not stream_id:
        QtWidgets.QMessageBox.warning(
            self.main_window,
            "Thiếu Stream ID",
            "Vui lòng nhập Stream ID!"
        )
        return
    
    if not password:
        QtWidgets.QMessageBox.warning(
            self.main_window,
            "Thiếu Password",
            "Vui lòng nhập Password!"
        )
        return
    
    # Cập nhật config với Stream ID và Password mới từ UI
    region = self.stream_config.get('region')
    StreamConfig.save_config(region, password, stream_id)
    self.stream_config = StreamConfig.load_config()
    
    # Create stream manager
    self.stream_manager = StreamManager()
    
    # Start stream
    if self.stream_manager.start_stream():
        self.stream_status.setText("🔴 LIVE - Đang stream...")
        self.stream_status.setStyleSheet("font-size: 12pt; font-weight: bold; color: #ff0000;")
        self.btn_start_stream.setEnabled(False)
        self.btn_stop_stream.setEnabled(True)
        self.btn_select_region.setEnabled(False)
        
        QtWidgets.QMessageBox.information(
            self.main_window,
            "Stream Started",
            "Đã bắt đầu streaming!\nKhách hàng có thể xem tại website."
        )
    else:
        QtWidgets.QMessageBox.critical(
            self.main_window,
            "Lỗi",
            "Không thể bắt đầu stream. Kiểm tra:\n"
            "1. FFmpeg đã cài đặt?\n"
            "2. MediaMTX server đang chạy?"
        )


def stop_streaming(self):
    """Dừng stream"""
    if self.stream_manager:
        self.stream_manager.stop_stream()
        self.stream_manager = None
        
        self.stream_status.setText("⚫ Offline")
        self.stream_status.setStyleSheet("font-size: 12pt; font-weight: bold; color: gray;")
        self.btn_start_stream.setEnabled(True)
        self.btn_stop_stream.setEnabled(False)
        self.btn_select_region.setEnabled(True)


def load_stream_config(self):
    """Load config hiện có nếu có"""
    from screen_selector import StreamConfig
    
    self.stream_config = StreamConfig.load_config()
    if self.stream_config:
        region = self.stream_config.get('region')
        password = self.stream_config.get('password')
        stream_id = self.stream_config.get('stream_id', 'default')
        
        if region:
            self.region_label.setText(
                f"✅ Đã chọn: {region['width']}x{region['height']} @ ({region['x']}, {region['y']})"
            )
            self.region_label.setStyleSheet("color: green;")
            self.btn_start_stream.setEnabled(True)
        
        if password:
            self.stream_password.setText(password)
        
        if stream_id:
            self.stream_id.setText(stream_id)
