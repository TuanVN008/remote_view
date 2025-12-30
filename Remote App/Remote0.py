import sys
import json
from PyQt5 import QtCore, QtWidgets
import pyautogui
import discord
import time
import datetime
import pygetwindow as gw
from PIL import ImageGrab
import ssl
from PyQt5 import QtGui
import asyncio

# Bỏ qua xác minh chứng chỉ SSL
ssl._create_default_https_context = ssl._create_unverified_context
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
class Ui_Remote(QtCore.QObject):
    def setupUi(self, Remote):
        Remote.setObjectName("Remote")
        Remote.resize(600, 600)
        
        # Central widget
        self.centralwidget = QtWidgets.QWidget(Remote)
        self.centralwidget.setObjectName("centralwidget")
        Remote.setCentralWidget(self.centralwidget)
        
        # Layouts
        grid_layout = QtWidgets.QGridLayout(self.centralwidget)
        
        # Labels and QLineEdits for `Token`, `ID Kênh`, `Tên cửa sổ Bot`
        # These are at the top of the UI
        labels = ["Token", "Channel ID", "Bot window name"]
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
        user_labels = ["Window name 1", "Window name 2", "Window name 3", "Window name 4",
                       "Window name 5", "Window name 6", "Window name 7", "Window name 8",
                       "Window name 9", "Window name 10", "Window name 11", "Window name 12"]
        
        # Lists to hold user ID QLineEdits and coordinates QLineEdits
        self.user_ids = []
        self.coordinates = []
        self.name_windows = []
        self.expiry_date_edits = []
        
        # Add labels and QLineEdits to grid layout for user IDs and coordinates
        for i, label in enumerate(user_labels):
            row = i + len(labels)  # Start rows after `Token`, `ID Kênh`, `Tên cửa sổ Bot`
            
            # Create and add QLabel for user ID
            id_label = QtWidgets.QLabel(label, self.centralwidget)
            grid_layout.addWidget(id_label, row, 0)

            # tên cửa sổ
            name_window = QtWidgets.QLineEdit(self.centralwidget)
            name_window.setPlaceholderText("Window name")
            grid_layout.addWidget(name_window, row, 1)
            self.name_windows.append(name_window)
            
            # Create and add QLineEdit for user ID
            user_id = QtWidgets.QLineEdit(self.centralwidget)
            user_id.setPlaceholderText("User ID")
            grid_layout.addWidget(user_id, row, 2)
            self.user_ids.append(user_id)
            
            # Create and add QLabel for coordinates
            coord_label = QtWidgets.QLabel("Coordinates x, y click:", self.centralwidget)
            grid_layout.addWidget(coord_label, row, 3)
            
            # Create and add QLineEdit for x coordinate
            x_coord = QtWidgets.QLineEdit(self.centralwidget)
            x_coord.setPlaceholderText("X")
            grid_layout.addWidget(x_coord, row, 4)
            
            # Create and add QLineEdit for y coordinate
            y_coord = QtWidgets.QLineEdit(self.centralwidget)
            y_coord.setPlaceholderText("Y")
            grid_layout.addWidget(y_coord, row, 5)                 
            
            # Hide the QLineEdit widgets for coordinates
            x_coord.hide()
            y_coord.hide()
            coord_label.hide()
            # Store coordinates QLineEdits in a tuple
            self.coordinates.append((x_coord, y_coord))
            
            # Thêm một QDateEdit cho ngày hết hạn
            # expiry_date_entry = QtWidgets.QDateEdit(self.centralwidget)
            # expiry_date_entry.setCalendarPopup(True)
            # default_expiry_date = QtCore.QDate(2024, 12, 31)
            # expiry_date_entry.setDate(default_expiry_date)
            # grid_layout.addWidget(expiry_date_entry, row, 6)
            # self.expiry_date_edits.append(expiry_date_entry)
            expiry_date_entry = QtWidgets.QDateEdit(self.centralwidget)
            expiry_date_entry.setCalendarPopup(True)
            expiry_date_entry.setDate(QtCore.QDate(2024, 12, 31))  # Đặt ngày hết hạn mặc định là cuối năm 2024
            expiry_date_entry.dateChanged.connect(lambda _, idx=i: self.on_date_changed(idx))  # Kết nối tín hiệu dateChanged với phương thức xử lý
            grid_layout.addWidget(expiry_date_entry, i + 3, 6)
            self.expiry_date_edits.append(expiry_date_entry)

            # Connect signals to save_data method
            user_id.textChanged.connect(self.save_data)
            x_coord.textChanged.connect(self.save_data)
            y_coord.textChanged.connect(self.save_data)
            name_window.textChanged.connect(self.save_data)
            expiry_date_entry.dateChanged.connect(self.save_data)
        # Buttons
        self.start_button = QtWidgets.QPushButton("Start", self.centralwidget)
        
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
        self.start_button.clicked.connect(self.start_daily_checker)
        self.start_button.clicked.connect(self.start_button.hide)

        # Khởi tạo bảng hiển thị (`QTableWidget`)
        self.message_table = QtWidgets.QTableWidget(self.centralwidget)
        self.message_table.setColumnCount(3)  # Xác định 2 cột cho bảng
        self.message_table.setHorizontalHeaderLabels(["Sender Name", "Content", "Time"])
        grid_layout.addWidget(self.message_table, len(labels) + len(user_labels), 2, 1, 8)
        
        # Thay đổi ô chọn ngôn ngữ thành QComboBox
        self.language_combobox = QtWidgets.QComboBox(self.centralwidget)
        self.language_combobox.addItems(["Tiếng Việt", "English"])  # Thêm các tùy chọn ngôn ngữ
        grid_layout.addWidget(self.language_combobox, len(labels) + len(user_labels) + 1, 0, 1, 2)
        
        # Kết nối sự kiện thay đổi ngôn ngữ với phương thức cập nhật
        self.language_combobox.currentIndexChanged.connect(self.update_language)

        # Set icon for the main window
        icon_path = "HLBots-logos.png"  # Replace "your_icon.png" with the path to your icon
        icon = QtGui.QIcon(icon_path)
        Remote.setWindowIcon(icon)
        
        self.daily_checker = None  # Reference to the daily checker thread

    # def on_date_changed(self, index):
    #     current_date = QtCore.QDate.currentDate()
    #     expiry_date = self.expiry_date_edits[index].date()
    #     if current_date > expiry_date:
    #         self.expiry_date_edits[index].setStyleSheet("background-color: red")
    #     else:
    #         self.expiry_date_edits[index].setStyleSheet("")

    @QtCore.pyqtSlot(int, bool)
    def highlight_expiry_date(self, index, expired):
        if expired:
            self.expiry_date_edits[index].setStyleSheet("background-color: red")
        else:
            self.expiry_date_edits[index].setStyleSheet("")

    def on_date_changed(self, index):
            current_date = QtCore.QDate.currentDate()
            expiry_date = self.expiry_date_edits[index].date()
            if current_date > expiry_date:
                self.highlight_expiry_date(index, expired=True)
            else:
                self.highlight_expiry_date(index, expired=False)

    def update_language(self):
        # Lấy văn bản của ngôn ngữ được chọn
        selected_language = self.language_combobox.currentText()
        # Cập nhật ngôn ngữ dựa trên văn bản được chọn
        if selected_language == "Tiếng Việt":
            self.language = "vietnamese"
        elif selected_language == "English":
            self.language = "english"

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
                    name_window_key = f"name_window_{i + 1}"
                    expiry_date_key = f"expiry_date_{i + 1}"

                    # Đặt giá trị cho `user_ids[i]` nếu có trong dữ liệu
                    if user_id_key in data:
                        self.user_ids[i].setText(str(data[user_id_key]))
                    
                    # Đặt giá trị cho `coordinates[i][0]` và `coordinates[i][1]` nếu có trong dữ liệu
                    if coord_x_key in data:
                        self.coordinates[i][0].setText(str(data[coord_x_key]))
                    if coord_y_key in data:
                        self.coordinates[i][1].setText(str(data[coord_y_key]))

                    if name_window_key in data:
                        self.name_windows[i].setText(str(data[name_window_key]))  
                    expiry_date_str = data.get(expiry_date_key)
                    if expiry_date_str:
                        expiry_date = QtCore.QDate.fromString(expiry_date_str, "yyyy-MM-dd")
                        self.expiry_date_edits[i].setDate(expiry_date)
          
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
            name_window_text = self.name_windows[i].text()
            expiry_date_text = self.expiry_date_edits[i].text()

            if name_window_text:
                data[f"name_window_{i + 1}"] = name_window_text
            else:
                data[f"name_window_{i + 1}"] = None

            if user_id_text.isdigit():
                data[f"user_id_{i + 1}"] = int(user_id_text)
            else:
                data[f"user_id_{i + 1}"] = None
            
            expiry_date = self.expiry_date_edits[i].date().toString("yyyy-MM-dd")
            data[f"expiry_date_{i + 1}"] = expiry_date
            # Lấy giá trị từ ô nhập liệu `coordinates[i][0]` (x_coord) và `coordinates[i][1]` (y_coord)
            x_text = self.coordinates[i][0].text()
            y_text = self.coordinates[i][1].text()
            
            # Chuyển đổi `x_coord` và `y_coord` sang số nguyên nếu là số hợp lệ
            data[f"x_coord_{i + 1}"] = int(x_text) if x_text.isdigit() else None
            data[f"y_coord_{i + 1}"] = int(y_text) if y_text.isdigit() else None
        
        # Lưu dữ liệu vào tệp JSON
        with open("data.json", "w") as file:
            json.dump(data, file, indent=4)

    def start_discord_bot(self):
        # Tạo một luồng riêng cho bot Discord
        self.discord_thread = QtCore.QThread()
        
        # Khởi tạo một đối tượng BotHandler và di chuyển nó vào luồng Discord
        selected_language = self.language_combobox.currentText()
        self.bot_handler = BotHandler(self.other_line_edits[0].text(), "data.json", selected_language)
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

         # Lấy thời gian hiện tại và định dạng theo kiểu mong muốn
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Thêm thời gian vào cột thứ 2 của hàng mới
        self.message_table.setItem(row_position, 2, QtWidgets.QTableWidgetItem(current_time))

    def start_daily_checker(self):
        if self.daily_checker is None or not self.daily_checker.isRunning():
            self.daily_checker = DailyChecker(self)
            self.daily_checker.start()

class DailyChecker(QtCore.QThread):
    def __init__(self, ui_remote):
        super().__init__()
        self.ui_remote = ui_remote
        self.running = True

    def run(self):
        while self.running:
            current_date = QtCore.QDate.currentDate()
            for i in range(12):
                expiry_date = self.ui_remote.expiry_date_edits[i].date()
                if current_date > expiry_date:
                    self.handle_expired_customer(i)
                    #self.highlight_expiry_date(i, expired=True)
                    QtCore.QMetaObject.invokeMethod(self.ui_remote, "highlight_expiry_date",
                                                    QtCore.Qt.QueuedConnection,
                                                    QtCore.Q_ARG(int, i),
                                                    QtCore.Q_ARG(bool, True))
                else:
                    #self.highlight_expiry_date(i, expired=False)
                    QtCore.QMetaObject.invokeMethod(self.ui_remote, "highlight_expiry_date",
                                                    QtCore.Qt.QueuedConnection,
                                                    QtCore.Q_ARG(int, i),
                                                    QtCore.Q_ARG(bool, False))
            # Sleep for 24 hours before checking again
            self.sleep(60*60*12)

    def stop(self):
        self.running = False
        self.quit()
        self.wait()

    def handle_expired_customer(self, index):
        x_coord = int(self.ui_remote.coordinates[index][0].text())
        y_coord = int(self.ui_remote.coordinates[index][1].text())
        blu_title = self.ui_remote.name_windows[index].text()
        
        with open("data.json", "r") as file:
            data = json.load(file)
        
        window_title_name = data.get("bot_window_name") 
        app_window = gw.getWindowsWithTitle(window_title_name)
        window = app_window[0] if app_window else None  

        if window is not None:
            absolute_x = window.left + x_coord
            absolute_y = window.top + y_coord   

            window_blue = gw.getWindowsWithTitle(blu_title)
            if window_blue:
                pyautogui.moveTo(absolute_x, absolute_y, 2)
                print(index)
                if index <= 5:
                    for _ in range(10):
                        pyautogui.scroll(10)
                else:
                    for _ in range(10):
                        pyautogui.scroll(-10)

                pyautogui.moveTo(absolute_x, absolute_y, 2)
                pyautogui.rightClick()
                pyautogui.moveTo(absolute_x + 20, absolute_y + 64, 1)
                pyautogui.click()
                pyautogui.moveTo(window.left + 266, window.top + 366, 1)
                pyautogui.click()

                print(f"Đã tạm dừng cho khách hàng số {index + 1}")
        else:
            print("Không tìm thấy cửa sổ Bot")

    # def highlight_expiry_date(self, index, expired):
    #     # expiry_date_edit = self.ui_remote.expiry_date_edits[index]
    #     # palette = expiry_date_edit.palette()
    #     # if expired:
    #     #     palette.setColor(QtGui.QPalette.Base, QtGui.QColor(255, 0, 0))  # Màu nền đỏ khi hết hạn
    #     # else:
    #     #     palette.setColor(QtGui.QPalette.Base, QtGui.QColor(255, 255, 255))  # Màu nền trắng mặc định khi chưa hết hạn
    #     # expiry_date_edit.setPalette(palette)
    #     if expired:
    #         self.ui_remote.expiry_date_edits[index].setStyleSheet("background-color: red")
    #     else:
    #         self.ui_remote.expiry_date_edits[index].setStyleSheet("")
    

class BotHandler(QtCore.QObject):
    # Định nghĩa các tín hiệu
    finished = QtCore.pyqtSignal()
    # Tín hiệu cho tin nhắn mới
    new_message = QtCore.pyqtSignal(str, str, str)

    def __init__(self, token, json_file_path, language, parent=None):
        super().__init__(parent)
        self.token = token
        self.json_file_path = json_file_path
        
        # Đọc `channel_id` từ tệp JSON và lưu trữ trong thuộc tính `self.channel_id`
        self.load_channel_id_from_json()
        # Tạo từ điển để lưu trữ thời gian gửi tin nhắn gần nhất của mỗi người dùng
        self.last_message_time = {}
        self.language = language
        
    def load_channel_id_from_json(self):
        try:
            # Đọc dữ liệu từ tệp JSON
            with open(self.json_file_path, "r") as file:
                data = json.load(file)
                # Lấy giá trị `channel_id` và lưu trữ nó trong `self.channel_id`
                self.channel_id = data.get("channel_id")
        except FileNotFoundError:
            print(f"Không tìm thấy tệp JSON '{self.json_file_path}'.")

    def run(self):
        # Khởi tạo bot Discord
        bot = discord.Client(intents=discord.Intents.all(), ws_timeout=999999)

        @bot.event
        async def on_ready():
            print(f"We have logged in as {bot.user}")

        @bot.event
        async def on_message(message):
            # Bỏ qua tin nhắn của bot
            if message.author == bot.user:
                return
            
            # Kiểm tra ID của kênh và bỏ qua tin nhắn nếu không đúng kênh
            if str(message.channel.id) != str(self.channel_id):
                return
            
            # Gửi tín hiệu tin nhắn mới đến giao diện người dùng
            sender_name = str(message.author)
            sender_id = str(message.author.id)
            content = message.content
            self.new_message.emit(sender_name, sender_id, content)
            # Kiểm tra thời gian gửi tin nhắn gần nhất của người dùng
            current_time = time.time()
            last_message_time = self.last_message_time.get(sender_id, 0)
            time_diff = int(current_time - last_message_time)

            if current_time - last_message_time < 60:  # Kiểm tra khoảng thời gian giữa các tin nhắn
                if self.language == "Tiếng Việt":
                    await message.channel.send(f"{message.author.mention}" "- Vui lòng đợi " f"{60 - time_diff}s để gửi lệnh tiếp theo")
                if self.language == "English":
                    await message.channel.send(f"{message.author.mention}" "- Please wait " f"{60 - time_diff}s before sending the next command")    
            else:    
                # Xử lý tin nhắn trực tiếp
                await self.process_message(message, sender_id)
                # Sau khi xử lý tin nhắn thành công, cập nhật last_message_time
                self.last_message_time[sender_id] = time.time()

        
        # Chạy bot Discord
        bot.run(self.token)
        
        # Kết thúc luồng sau khi bot dừng
        self.finished.emit()

    # Đảm bảo process_message là phương thức bất đồng bộ
    async def process_message(self, message, sender_id):
        # Đặt các giá trị cần kiểm tra trong một tập hợp
        valid_commands = {"start", "stop", "view"}

        # Kiểm tra xem nội dung tin nhắn có phải là một trong các lệnh hợp lệ và kênh có đúng ID không
        if message.content.strip().lower() in valid_commands and message.channel.id == self.channel_id:
            # Đọc dữ liệu từ tệp JSON
            try:
                with open(self.json_file_path, "r") as file:
                    data = json.load(file)
                
                user_id_to_index = {str(data[f"user_id_{i}"]): i for i in range(1, 13)}
                index = user_id_to_index.get(sender_id)
                if index is not None:
                    x_coord_key = f"x_coord_{index}"
                    y_coord_key = f"y_coord_{index}"
                    x_coord = data.get(x_coord_key)
                    y_coord = data.get(y_coord_key)

                    window_title_name = data.get("bot_window_name")

                    blu_title = f"name_window_{index}"
                    blu_title_name = data.get(blu_title)

                    expiry_date_key = f"expiry_date_{index}"
                    expiry_date_key_get = data.get(expiry_date_key)

                    app_window = gw.getWindowsWithTitle(window_title_name)
                    window = app_window[0] if app_window else None   
                    # Kiểm tra tọa độ hợp lệ
                    if x_coord is not None and y_coord is not None and window:
                         
                        absolute_x = window.left + x_coord
                        absolute_y = window.top + y_coord

                        expiry_date = QtCore.QDate.fromString(expiry_date_key_get, QtCore.Qt.ISODate)
                        # Kiểm tra nếu còn dưới 5 ngày
                        today = QtCore.QDate.currentDate()
                        days_remaining = today.daysTo(expiry_date)
                        if 0 <= days_remaining <= 5:
                            # Gửi thông báo đến kênh Discord cho người dùng
                            if self.language == "Tiếng Việt":
                                await message.channel.send(f"{message.author.mention} - Bạn còn {days_remaining} ngày trước khi hết hạn. Gia hạn để sử dụng tiếp đi bạn ơi!!! 🥰")
                            if self.language == "English":
                                await message.channel.send(f"{message.author.mention} - You have {days_remaining} days left before expiry. Please renew for further use, my friend!!! 🥰")
                        # Kiểm tra nếu ngày hết hạn đã qua
                        if today > expiry_date:
                            # Ngăn người dùng thực hiện các thao tác start, stop, view
                            # Gửi thông báo đến kênh Discord cho người dùng
                            if self.language == "Tiếng Việt":
                                await message.channel.send(f"{message.author.mention} - Bạn đã hết thời gian sử dụng. Gia hạn để sử dụng tiếp đi bạn ơi!!! 🥰")
                            if self.language == "English":
                                await message.channel.send(f"{message.author.mention} - You have expired. Please renew for further use, my friend!!! 🥰")
                            return
                        else:
                            if message.content.strip().lower() == "start":

                                window_blue = gw.getWindowsWithTitle(blu_title_name)
                                if window_blue:
                                    if self.language == "Tiếng Việt":
                                        await message.channel.send(content=f"{message.author.mention}""- Game đang hoạt động, gửi lệnh view để xem màn hình Game")
                                    if self.language == "English":    
                                        await message.channel.send(content=f"{message.author.mention}""- Game is active, send view command to see Game screen")
                                else:
                                    if index <= 6:
                                        pyautogui.moveTo(absolute_x, absolute_y, 2)
                                        for _ in range(10):
                                            pyautogui.scroll(10)
                                    else:
                                        pyautogui.moveTo(absolute_x, absolute_y, 2)
                                        for _ in range(10):
                                            pyautogui.scroll(-10)
                                    pyautogui.click()
                                    if self.language == "Tiếng Việt":
                                        await message.channel.send(content=f"{message.author.mention}""- Đã khởi động HLBots, gửi lệnh view để xem màn hình Game")
                                    if self.language == "English": 
                                        await message.channel.send(content=f"{message.author.mention}""- Started HLBots, sent view command to view Game screen")    
                                    # time.sleep(5)
                                    # window_blue = gw.getWindowsWithTitle(blu_title_name)
                                    # if window_blue:
                                    #     window_blue = window_blue[0]
                                    #     window_blue.minimize()
                                    # else:
                                    #     print("Chưa khởi động Bluestack kịp")

                            elif message.content.strip().lower() == "stop":
                                window_blue = gw.getWindowsWithTitle(blu_title_name)
                                if window_blue:
                                    if index <= 6:
                                        pyautogui.moveTo(absolute_x, absolute_y, 2)
                                        for _ in range(10):
                                            pyautogui.scroll(10)
                                    else:
                                        pyautogui.moveTo(absolute_x, absolute_y, 2)
                                        for _ in range(10):
                                            pyautogui.scroll(-10)
                                    pyautogui.moveTo(absolute_x, absolute_y, 2)
                                    pyautogui.rightClick()
                                    pyautogui.moveTo(absolute_x + 20, absolute_y + 64, 1)
                                    pyautogui.click()
                                    pyautogui.moveTo(window.left + 266, window.top + 366, 1)
                                    pyautogui.click()
                                    if self.language == "Tiếng Việt":
                                        await message.channel.send(content=f"{message.author.mention}""- Đã tạm dừng HLBots")
                                    if self.language == "English":
                                        await message.channel.send(content=f"{message.author.mention}"" - HLBots paused")    
                                else:
                                    if self.language == "Tiếng Việt":
                                        await message.channel.send(content=f"{message.author.mention}""- Game đã tạm dừng trước đó, hãy gửi lệnh start nếu bạn muốn bắt đầu chạy Auto")
                                    if self.language == "English":
                                        await message.channel.send(content=f"{message.author.mention}""- Game has paused before, send start command if you want to start running Auto")
                            elif message.content.strip().lower() == "view":
                                
                                window_blue = gw.getWindowsWithTitle(blu_title_name)
                                if not window_blue:
                                    if self.language == "Tiếng Việt":
                                        await message.channel.send(content=f"{message.author.mention}""- Không lấy được hình ảnh do Game đã tạm dừng")
                                    if self.language == "English":
                                        await message.channel.send(content=f"{message.author.mention}""- Unable to get image because Game has paused")    
                                else:
                                    window_blue = window_blue[0]  # Lấy cửa sổ đầu tiên trong danh sách
                                    window_blue.restore()
                                    time.sleep(1)
                                    # Tạo đường dẫn tệp để lưu ảnh chụp màn hình
                                    screenshot_path = f"{blu_title_name}_screenshot.png"
                                    left, top, right, bottom = window_blue.left + 150, window_blue.top + 30, window_blue.right - 30, window_blue.bottom
                                    
                                    # Chụp ảnh màn hình của cửa sổ
                                    screenshot = ImageGrab.grab(bbox=(left, top, right, bottom))
                                    # Lưu ảnh chụp màn hình vào một tập tin
                                    screenshot.save(screenshot_path)
                                    with open(screenshot_path, 'rb') as file:
                                        if self.language == "Tiếng Việt":
                                            await message.channel.send(content=f"{message.author.mention}""- HLBots hân hạnh được phục vụ bạn :yum:",
                                            file=discord.File(file, f"{blu_title_name}_screenshot.png")
                                        )
                                        if self.language == "English":
                                            await message.channel.send(content=f"{message.author.mention}""- HLBots is pleased to serve you :yum:",
                                            file=discord.File(file, f"{blu_title_name}_screenshot.png")
                                        )
                                    window_blue.minimize()  

            except FileNotFoundError:
                print(f"Không tìm thấy tệp JSON '{self.json_file_path}'.")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    Remote = QtWidgets.QMainWindow()
    ui = Ui_Remote()
    ui.setupUi(Remote)
    Remote.show()
    sys.exit(app.exec_())
