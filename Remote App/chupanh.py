# import pygetwindow as gw
# from PIL import ImageGrab
# import time
# # Tìm cửa sổ có tên "hoanlerok1"
# window = gw.getWindowsWithTitle("hoanlerok1")

# if not window:
#     print("Không tìm thấy cửa sổ 'hoanlerok1'.")
# else:
#     window = window[0]  # Lấy cửa sổ đầu tiên trong danh sách (nếu có nhiều cửa sổ)




# if window:
#     # Đưa cửa sổ ra phía trước
#     window.activate()
#     time.sleep(1)
    
#     # Lấy tọa độ của cửa sổ
#     left, top, right, bottom = window.left, window.top, window.right, window.bottom
    
#     # Chụp ảnh màn hình của cửa sổ
#     screenshot = ImageGrab.grab(bbox=(left, top, right, bottom))
    
#     # Lưu ảnh chụp màn hình vào một tập tin
#     screenshot.save("hoanlerok1_screenshot.png")
#     print("Ảnh chụp màn hình đã được lưu thành 'hoanlerok1_screenshot.png'.")

import discord
import pygetwindow as gw
from PIL import ImageGrab
import time

# Thay đổi token và channel_id theo nhu cầu của bạn
DISCORD_BOT_TOKEN = 'MTE4NTg2MTQxNzMwMDEzNTk1Ng.GQVGK3.1riI8YzEyivSagjeZOcz_5xt78cPA6vz59o6B0'
DISCORD_CHANNEL_ID = 1182222383738789978  # Thay đổi bằng ID kênh Discord của bạn

# Hàm chụp ảnh màn hình và gửi lên kênh Discord
async def capture_and_send_screenshot(channel):
    # Tìm cửa sổ có tên "hoanlerok1"
    window = gw.getWindowsWithTitle("hoanlerok1")

    if not window:
        await channel.send("Không tìm thấy cửa sổ 'hoanlerok1'.")
    else:
        window = window[0]  # Lấy cửa sổ đầu tiên trong danh sách (nếu có nhiều cửa sổ)
        
        # Đưa cửa sổ ra phía trước
        try:
            window.restore()
        except gw.PyGetWindowException as e:
            print(f"Error activating window: {e}")
            await channel.send("Có lỗi trong quá trình kích hoạt cửa sổ.")

        time.sleep(1)
        
        # Lấy tọa độ của cửa sổ
        left, top, right, bottom = window.left, window.top, window.right, window.bottom
        
        # Chụp ảnh màn hình của cửa sổ
        screenshot = ImageGrab.grab(bbox=(left, top, right, bottom))
        
        # Lưu ảnh chụp màn hình vào một tập tin
        screenshot_path = "hoanlerok1_screenshot.png"
        screenshot.save(screenshot_path)
        print(f"Ảnh chụp màn hình đã được lưu thành '{screenshot_path}'.")
        
        # Gửi ảnh chụp màn hình lên kênh Discord
        with open(screenshot_path, 'rb') as file:
            await channel.send(file=discord.File(file, 'hoanlerok1_screenshot.png'))
            window.minimize()
            print("Ảnh chụp màn hình đã được gửi lên kênh Discord.")

# Khởi tạo bot Discord với intents
class MyClient(discord.Client):
    async def on_ready(self):
        print(f'Đã đăng nhập với tên: {self.user}')

    async def on_message(self, message):
        # Bỏ qua tin nhắn của bot
        if message.author == self.user:
            return
        
        # Kiểm tra kênh
        if message.channel.id != DISCORD_CHANNEL_ID:
            return
        
        # Kiểm tra lệnh
        content = message.content.strip().lower()
        if content == "view":
            # Gọi hàm chụp ảnh và gửi lên kênh Discord
            await capture_and_send_screenshot(message.channel)
        
# Thiết lập intents cho bot
intents = discord.Intents.default()
intents.message_content = True  # Đảm bảo bot có thể gửi tin nhắn

# Khởi tạo bot
client = MyClient(intents=intents)
client.run(DISCORD_BOT_TOKEN)

