import sys
import json
from PyQt5 import QtCore, QtGui, QtWidgets
import pyautogui
import discord
import asyncio

try:
    _orig_send = discord.abc.Messageable.send
    async def _safe_send(self, *args, **kwargs):
        delay = 1.0
        for _ in range(6):
            try:
                return await _orig_send(self, *args, **kwargs)
            except discord.errors.HTTPException as e:
                if 'Too Many Requests' in str(e) or '429' in str(e):
                    print('safe_send: rate limited, retrying in', delay)
                    await asyncio.sleep(delay)
                    delay *= 2
                    continue
                raise
    discord.abc.Messageable.send = _safe_send
except Exception as e:
    print('safe_send patch failed:', e)

class Ui_Remote(object):
    def setupUi(self, Remote):
        Remote.setObjectName("Remote")
        Remote.resize(600, 400)
        
        # Central widget
        self.centralwidget = QtWidgets.QWidget(Remote)
        self.centralwidget.setObjectName("centralwidget")
        Remote.setCentralWidget(self.centralwidget)
        
        # Layouts
        grid_layout = QtWidgets.QGridLayout(self.centralwidget)
        
        # Labels and QLineEdits for `Token`, `ID Kênh`, `Tên cửa sổ Bot`
        # These are at the top of the UI
        labels = ["Token", "ID Kênh", "Tên cửa sổ Bot"]
        self.other_line_edits = []
        for i, label in enumerate(labels):
            label_widget = QtWidgets.QLabel(label, self.centralwidget)
            grid_layout.addWidget(label_widget, i, 0)
            
            line_edit = QtWidgets.QLineEdit(self.centralwidget)
            grid_layout.addWidget(line_edit, i, 1)
            
            # Add the line_edit to the list
            self.other_line_edits.append(line_edit)
            
            # Connect the line_edit to save_data method
            line_edit.textChanged.connect(self.save_data)
        
        # Labels and QLineEdits for ID người dùng and coordinates
        user_labels = ["ID Người dùng 1", "ID Người dùng 2", "ID Người dùng 3", "ID Người dùng 4",
                       "ID Người dùng 5", "ID Người dùng 6", "ID Người dùng 7", "ID Người dùng 8",
                       "ID Người dùng 9", "ID Người dùng 10", "ID Người dùng 11", "ID Người dùng 12"]
        
        # Lists to hold user ID QLineEdits and coordinates QLineEdits
        self.user_ids = []
        self.coordinates = []
        self.coordinates1 = []
        self.width_height = []
        
        # Add labels and QLineEdits to grid layout for user IDs and coordinates
        for i, label in enumerate(user_labels):
            row = i + len(labels)  # Start rows after `Token`, `ID Kênh`, `Tên cửa sổ Bot`
            
            # Create and add QLabel for user ID
            id_label = QtWidgets.QLabel(label, self.centralwidget)
            grid_layout.addWidget(id_label, row, 0)
            
            # Create and add QLineEdit for user ID
            user_id = QtWidgets.QLineEdit(self.centralwidget)
            grid_layout.addWidget(user_id, row, 1)
            self.user_ids.append(user_id)
            
            # Create and add QLabel for coordinates
            coord_label = QtWidgets.QLabel("Toạ độ x, y click:", self.centralwidget)
            grid_layout.addWidget(coord_label, row, 2)
            
            # Create and add QLineEdit for x coordinate
            x_coord = QtWidgets.QLineEdit(self.centralwidget)
            x_coord.setPlaceholderText("X")
            grid_layout.addWidget(x_coord, row, 3)
            
            # Create and add QLineEdit for y coordinate
            y_coord = QtWidgets.QLineEdit(self.centralwidget)
            y_coord.setPlaceholderText("Y")
            grid_layout.addWidget(y_coord, row, 4)

            # Tọa độ chụp ảnh
            coord_label1 = QtWidgets.QLabel("Toạ độ x, y chụp ảnh:", self.centralwidget)
            grid_layout.addWidget(coord_label1, row, 5)
            
            # X
            x_coord1 = QtWidgets.QLineEdit(self.centralwidget)
            x_coord1.setPlaceholderText("X")
            grid_layout.addWidget(x_coord1, row, 6)
            
            # Y
            y_coord1 = QtWidgets.QLineEdit(self.centralwidget)
            y_coord1.setPlaceholderText("Y")
            grid_layout.addWidget(y_coord1, row, 7)

            # rộng, cao
            width = QtWidgets.QLineEdit(self.centralwidget)
            width.setPlaceholderText("Rộng")
            grid_layout.addWidget(width, row, 8)
            
            # Create and add QLineEdit for y coordinate
            height = QtWidgets.QLineEdit(self.centralwidget)
            height.setPlaceholderText("Cao")
            grid_layout.addWidget(height, row, 9)                   
            
            # Store coordinates QLineEdits in a tuple
            self.coordinates.append((x_coord, y_coord))
            self.coordinates1.append((x_coord1, y_coord1))
            self.width_height.append((width, height))
            
            # Connect signals to save_data method
            user_id.textChanged.connect(self.save_data)
            x_coord.textChanged.connect(self.save_data)
            y_coord.textChanged.connect(self.save_data)
            x_coord1.textChanged.connect(self.save_data)
            y_coord1.textChanged.connect(self.save_data)
            width.textChanged.connect(self.save_data)
            height.textChanged.connect(self.save_data)
        
        # Buttons
        self.start_button = QtWidgets.QPushButton("Bắt Đầu", self.centralwidget)
        
        # Add buttons to grid layout
        grid_layout.addWidget(self.start_button, len(labels) + len(user_labels), 0, 1, 2)
        
        # Menu bar and status bar
        self.menubar = QtWidgets.QMenuBar(Remote)
        Remote.setMenuBar(self.menubar)
        
        self.statusbar = QtWidgets.QStatusBar(Remote)
        Remote.setStatusBar(self.statusbar)
        
        # Set window title
        Remote.setWindowTitle("Remote Tool")
        
        # Load data when starting the program
        self.load_data()
        
        QtCore.QMetaObject.connectSlotsByName(Remote)

        # Kết nối sự kiện nhấn nút "Bắt Đầu" với hàm `start_discord_bot`
        self.start_button.clicked.connect(self.start_discord_bot)  

        # Khởi tạo bảng hiển thị (`QTableWidget`)
        self.message_table = QtWidgets.QTableWidget(self.centralwidget)
        self.message_table.setColumnCount(2)  # Xác định 2 cột cho bảng
        self.message_table.setHorizontalHeaderLabels(["Tên Người Nhắn", "Nội Dung"])
        grid_layout.addWidget(self.message_table, len(labels) + len(user_labels), 2, 1, 8)

    def load_data(self):
        # Đọc dữ liệu từ tệp JSON và điền vào các ô nhập liệu `QLineEdit`
        try:
            with open("data.json", "r") as file:
                data = json.load(file)
                
                # Đọc dữ liệu cho `Token`, `ID Kênh`, `Tên cửa sổ Bot`
                other_keys = ["token", "channel_id", "bot_window_name"]
                for i, key in enumerate(other_keys):
                    if key in data:
                        # Đặt giá trị cho `token` và `bot_window_name`
                        # `channel_id` được đọc từ dữ liệu JSON
                        self.other_line_edits[i].setText(str(data[key]))
                
                # Đọc dữ liệu cho user IDs và coordinates
                for i in range(12):
                    user_id_key = f"user_id_{i + 1}"
                    coord_x_key = f"x_coord_{i + 1}"
                    coord_y_key = f"y_coord_{i + 1}"
                    coord_x_key1 = f"x_coord1_{i + 1}"
                    coord_y_key1 = f"y_coord1_{i + 1}"
                    width = f"width_{i + 1}"
                    height = f"height_{i + 1}"
                    
                    # Đặt giá trị cho `user_ids[i]` nếu có trong dữ liệu
                    if user_id_key in data:
                        self.user_ids[i].setText(str(data[user_id_key]))
                    
                    # Đặt giá trị cho `coordinates[i][0]` và `coordinates[i][1]` nếu có trong dữ liệu
                    if coord_x_key in data:
                        self.coordinates[i][0].setText(str(data[coord_x_key]))
                    if coord_y_key in data:
                        self.coordinates[i][1].setText(str(data[coord_y_key]))
                    if coord_x_key1 in data:
                        self.coordinates1[i][0].setText(str(data[coord_x_key1]))
                    if coord_y_key1 in data:
                        self.coordinates1[i][1].setText(str(data[coord_y_key1])) 
                    if width in data:
                        self.width_height[i][0].setText(str(data[width]))
                    if height in data:
                        self.width_height[i][1].setText(str(data[height]))       
        except FileNotFoundError:
            # Nếu tệp không tồn tại, tiếp tục mà không tải dữ liệu
            pass

    def save_data(self):
        # Lưu dữ liệu từ các ô `QLineEdit` vào tệp JSON
        data = {}
        
        # Lưu `Token`, `ID Kênh`, `Tên cửa sổ Bot`
        other_keys = ["token", "channel_id", "bot_window_name"]
        for i, key in enumerate(other_keys):
            text_value = self.other_line_edits[i].text()  # Lấy giá trị văn bản từ QLineEdit
            
            # Lưu `token` và `bot_window_name` dưới dạng văn bản
            if key == "token" or key == "bot_window_name":
                data[key] = text_value  # Lưu giá trị như văn bản
            else:
                # Chuyển đổi `channel_id` sang số nguyên (nếu là số hợp lệ)
                if text_value.isdigit():
                    data[key] = int(text_value)
                else:
                    data[key] = None  # Xử lý nếu dữ liệu không hợp lệ hoặc chuỗi rỗng
        
        # Lưu `user_id_`, `x_coord_` và `y_coord_` dưới dạng số nguyên
        for i in range(12):
            # Lấy giá trị từ ô nhập liệu `user_ids[i]`, kiểm tra nếu giá trị là số
            user_id_text = self.user_ids[i].text()
            if user_id_text.isdigit():
                data[f"user_id_{i + 1}"] = int(user_id_text)
            else:
                data[f"user_id_{i + 1}"] = None
            
            # Lấy giá trị từ ô nhập liệu `coordinates[i][0]` (x_coord) và `coordinates[i][1]` (y_coord)
            x_text = self.coordinates[i][0].text()
            y_text = self.coordinates[i][1].text()
            
            # Chuyển đổi `x_coord` và `y_coord` sang số nguyên nếu là số hợp lệ
            data[f"x_coord_{i + 1}"] = int(x_text) if x_text.isdigit() else None
            data[f"y_coord_{i + 1}"] = int(y_text) if y_text.isdigit() else None

            x_text1 = self.coordinates1[i][0].text()
            y_text1 = self.coordinates1[i][1].text()
            
            # Chuyển đổi `x_coord` và `y_coord` sang số nguyên nếu là số hợp lệ
            data[f"x_coord1_{i + 1}"] = int(x_text1) if x_text1.isdigit() else None
            data[f"y_coord1_{i + 1}"] = int(y_text1) if y_text1.isdigit() else None    

            width = self.width_height[i][0].text()
            height = self.width_height[i][1].text() 

            data[f"width_{i + 1}"] = int(width) if width.isdigit() else None
            data[f"height_{i + 1}"] = int(height) if height.isdigit() else None
        
        # Lưu dữ liệu vào tệp JSON
        with open("data.json", "w") as file:
            json.dump(data, file, indent=4)

    def start_discord_bot(self):
        # Tạo một luồng riêng cho bot Discord
        self.discord_thread = QtCore.QThread()
        
        # Khởi tạo một đối tượng BotHandler và di chuyển nó vào luồng Discord
        self.bot_handler = BotHandler(self.other_line_edits[0].text(), "data.json")
        self.bot_handler.moveToThread(self.discord_thread)
        
        # Kết nối tín hiệu và khe cắm
        self.discord_thread.started.connect(self.bot_handler.run)
        self.bot_handler.finished.connect(self.discord_thread.quit)
        self.bot_handler.finished.connect(self.bot_handler.deleteLater)
        self.discord_thread.finished.connect(self.discord_thread.deleteLater)
        
        # Khởi chạy luồng Discord
        self.discord_thread.start()

        # Kết nối tín hiệu của BotHandler với phương thức để cập nhật bảng
        self.bot_handler.new_message.connect(self.add_message_to_table)

    def add_message_to_table(self, sender_name, sender_id, content):
        # Thêm một hàng mới vào bảng khi nhận tin nhắn mới
        row_position = self.message_table.rowCount()
        self.message_table.insertRow(row_position)
        
        # Thêm dữ liệu vào cột
        self.message_table.setItem(row_position, 0, QtWidgets.QTableWidgetItem(sender_name))
        self.message_table.setItem(row_position, 1, QtWidgets.QTableWidgetItem(content))        

class BotHandler(QtCore.QObject):
    # Định nghĩa các tín hiệu
    finished = QtCore.pyqtSignal()
    # Tín hiệu cho tin nhắn mới
    new_message = QtCore.pyqtSignal(str, str, str)   

    def __init__(self, token, json_file_path, parent=None):
        super().__init__(parent)
        self.token = token
        self.json_file_path = json_file_path

    def run(self):
        # Khởi tạo bot Discord
        bot = discord.Client(intents=discord.Intents.all(), ws_timeout=999999)     

        # Tạo bảng tra cứu ID người dùng
        user_id_to_index = {}
        try:
            # Đọc dữ liệu từ tệp JSON và tạo bảng tra cứu
            with open(self.json_file_path, "r") as file:
                data = json.load(file)
                for i in range(1, 13):
                    user_id_key = f"user_id_{i}"
                    if user_id_key in data and data[user_id_key] is not None:
                        user_id_to_index[str(data[user_id_key])] = i
        except FileNotFoundError:
            print(f"Không tìm thấy tệp JSON '{self.json_file_path}'.")

        @bot.event
        async def on_ready():
            print(f"We have logged in as {bot.user}")

        @bot.event
        async def on_message(message):
            # Gửi tín hiệu tin nhắn mới đến giao diện người dùng
            sender_name = str(message.author)
            sender_id = str(message.author.id)
            content = message.content
            self.new_message.emit(sender_name, sender_id, content)

            # Kiểm tra nếu tin nhắn là lệnh "start"
            if message.content.strip().lower() == "start":
                # Lấy ID người dùng gửi lệnh
                user_id = str(message.author.id)
                
                # Tra cứu số thứ tự tương ứng
                index = user_id_to_index.get(user_id)
                if index is not None:
                    x_coord_key = f"x_coord_{index}"
                    y_coord_key = f"y_coord_{index}"
                    
                    # Đọc tọa độ từ dữ liệu JSON
                    try:
                        with open(self.json_file_path, "r") as file:
                            data = json.load(file)
                        
                        # Lấy tọa độ tương ứng
                        x_coord = data.get(x_coord_key)
                        y_coord = data.get(y_coord_key)
                        
                        # Kiểm tra tọa độ hợp lệ
                        if x_coord is not None and y_coord is not None:
                            # Di chuyển chuột và click
                            pyautogui.moveTo(x_coord, y_coord)
                            pyautogui.click()
                            
                            # Gửi phản hồi
                            await message.channel.send(f"Clicked at ({x_coord}, {y_coord}) for user ID {user_id}")
                            width, height = 300, 300
                            # Chụp ảnh màn hình tại tọa độ và kích thước xác định
                            screenshot = pyautogui.screenshot(region=(x_coord, y_coord, width, height))

                            # Crop ảnh
                            # Thay thế `width` và `height` bằng kích thước khu vực bạn muốn crop
                            crop_region = (0, 0, width, height)
                            cropped_image = screenshot.crop(crop_region)
                            
                            # Lưu ảnh đã crop
                            cropped_image_path = f"cropped_image_{user_id}.png"
                            cropped_image.save(cropped_image_path)
                            
                            # Gửi ảnh đã crop vào kênh Discord
                            with open(cropped_image_path, "rb") as f:
                                await message.channel.send(file=discord.File(f, filename=cropped_image_path))
                            
                            # Xóa ảnh sau khi gửi (tùy chọn, bạn có thể giữ hoặc xóa)
                            # os.remove(cropped_image_path)
                        else:
                            await message.channel.send(f"Tọa độ không hợp lệ cho user ID {user_id}.")
                    except FileNotFoundError:
                        await message.channel.send(f"Không tìm thấy tệp JSON '{self.json_file_path}'.")
                else:
                    await message.channel.send(f"User ID {user_id} không tồn tại trong dữ liệu.")

            # Kiểm tra nếu tin nhắn là lệnh "start"
            if message.content.strip().lower() == "view":
                # Lấy ID người dùng gửi lệnh
                user_id = str(message.author.id)
                
                # Tra cứu số thứ tự tương ứng
                index = user_id_to_index.get(user_id)
                if index is not None:
                    width_key = f"width_{index}"
                    height_key = f"height_{index}"
                    x_coord_key1 = f"x_coord1_{index}"
                    y_coord_key1 = f"y_coord1_{index}"
                    
                    # Đọc tọa độ từ dữ liệu JSON
                    try:
                        with open(self.json_file_path, "r") as file:
                            data = json.load(file)

                        # Lấy tọa độ tương ứng
                        x_coord1 = data.get(x_coord_key1)
                        y_coord1 = data.get(y_coord_key1)

                        #lấy rộng cao
                        width = data.get(width_key)
                        height = data.get(height_key)
                        
                        # Kiểm tra tọa độ hợp lệ
                        if x_coord1 is not None and y_coord1 is not None:
                            # Chụp ảnh màn hình tại tọa độ và kích thước xác định
                            screenshot = pyautogui.screenshot(region=(x_coord1, y_coord1, width, height))

                            # Crop ảnh
                            # Thay thế `width` và `height` bằng kích thước khu vực bạn muốn crop
                            #crop_region = (x_coord1, y_coord1, width, height)
                            #cropped_image = screenshot.crop(crop_region)
                            
                            # Lưu ảnh đã crop
                            cropped_image_path = f"screenshot_{user_id}.png"
                            screenshot.save(cropped_image_path)
                            
                            # Gửi ảnh đã crop vào kênh Discord
                            with open(cropped_image_path, "rb") as f:
                                await message.channel.send(file=discord.File(f, filename=cropped_image_path))
                            
                            # Xóa ảnh sau khi gửi (tùy chọn, bạn có thể giữ hoặc xóa)
                            # os.remove(cropped_image_path)
                        else:
                            await message.channel.send(f"Tọa độ không hợp lệ cho user ID {user_id}.")
                    except FileNotFoundError:
                        await message.channel.send(f"Không tìm thấy tệp JSON '{self.json_file_path}'.")
                else:
                    await message.channel.send(f"User ID {user_id} không tồn tại trong dữ liệu.")                    
        
        # Chạy bot Discord
        bot.run(self.token)
        
        # Kết thúc luồng sau khi bot dừng
        self.finished.emit()



if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    Remote = QtWidgets.QMainWindow()
    ui = Ui_Remote()
    ui.setupUi(Remote)
    Remote.show()
    sys.exit(app.exec_())
