# HLBots Live Viewer - Setup Guide

## 📋 Tổng Quan

Tính năng Live Viewer cho phép khách hàng xem màn hình game đang chạy theo thời gian thực thông qua website.

### Kiến trúc:
```
Remote App (PC) → MediaMTX Server → Next.js Website → Khách hàng
     ↓                    ↓                 ↓
Capture screen      Stream relay      Video player
```

---

## 🚀 Cài Đặt

### 1. Remote App (Python)

**Cài đặt thư viện:**
```bash
pip install pillow
pip install tkinter  # Thường có sẵn
```

**File mới đã tạo:**
- `screen_selector.py` - Tool chọn vùng màn hình
- `stream_manager.py` - Quản lý FFmpeg streaming
- `streaming_ui_additions.py` - UI controls cho Remote.py

**Tích hợp vào Remote.py:**

Thêm vào đầu file `Remote.py`:
```python
from screen_selector import ScreenRegionSelector, StreamConfig
from stream_manager import StreamManager
```

Thêm vào class `Ui_Remote`, trong method `setupUi()`, sau phần user windows:
```python
# Import các functions từ streaming_ui_additions.py
from streaming_ui_additions import (
    add_streaming_controls,
    select_screen_region,
    start_streaming,
    stop_streaming,
    load_stream_config
)

# Thêm vào class
self.add_streaming_controls = add_streaming_controls.__get__(self, Ui_Remote)
self.select_screen_region = select_screen_region.__get__(self, Ui_Remote)
self.start_streaming = start_streaming.__get__(self, Ui_Remote)
self.stop_streaming = stop_streaming.__get__(self, Ui_Remote)
self.load_stream_config = load_stream_config.__get__(self, Ui_Remote)

# Gọi sau khi tạo xong 12 user windows
current_row = 16  # Điều chỉnh theo số row hiện tại
current_row = self.add_streaming_controls(grid_layout, current_row)
```

### 2. MediaMTX Server

**Download & Install:**
```bash
# Windows:
# 1. Download từ: https://github.com/bluenviron/mediamtx/releases
# 2. Extract và chạy mediamtx.exe

# Linux VPS:
wget https://github.com/bluenviron/mediamtx/releases/download/v1.5.0/mediamtx_v1.5.0_linux_amd64.tar.gz
tar -xzf mediamtx_v1.5.0_linux_amd64.tar.gz
chmod +x mediamtx
./mediamtx
```

**Config (mediamtx.yml):**
```yaml
# Basic settings
logLevel: info
logDestinations: [stdout]

# RTMP input
rtmp: yes
rtmpAddress: :1935

# HLS output
hls: yes
hlsAddress: :8888
hlsAlwaysRemux: yes
hlsVariant: lowLatency
hlsSegmentCount: 7
hlsSegmentDuration: 1s
hlsPartDuration: 200ms

# WebRTC (optional, for lower latency)
webrtc: yes
webrtcAddress: :8889

# Stream path
paths:
  hlbots:
    source: publisher
```

**Chạy server:**
```bash
# Windows - Chạy trên cùng PC với Remote App
mediamtx.exe

# Linux - Chạy dưới nền
nohup ./mediamtx > mediamtx.log 2>&1 &
```

### 3. FFmpeg

**Cài đặt FFmpeg:**
```bash
# Windows:
# 1. Download: https://www.gyan.dev/ffmpeg/builds/
# 2. Extract vào C:\ffmpeg
# 3. Thêm C:\ffmpeg\bin vào PATH

# Kiểm tra:
ffmpeg -version
```

### 4. Next.js Website

**Install dependencies:**
```bash
npm install hls.js
```

**File mới đã tạo:**
- `app/[locale]/viewer/page.tsx` - Trang login
- `app/[locale]/viewer/ViewerLogin.tsx` - Login component
- `app/[locale]/viewer/stream/page.tsx` - Trang stream
- `app/[locale]/viewer/stream/StreamPlayer.tsx` - Video player
- `app/api/viewer/auth/route.ts` - API authentication
- `app/api/viewer/check/route.ts` - Check auth session
- `app/api/viewer/status/route.ts` - Stream status

**Environment variables (.env.local):**
```env
# Stream URL - Thay đổi nếu MediaMTX chạy trên VPS
STREAM_URL=http://localhost:8888/hlbots/index.m3u8

# Hoặc nếu dùng VPS:
# STREAM_URL=http://your-vps-ip:8888/hlbots/index.m3u8
```

**Build & Run:**
```bash
npm run dev  # Development
npm run build && npm start  # Production
```

---

## 📖 Hướng Dẫn Sử Dụng

### Cho Admin (Chạy Remote App):

1. **Mở Remote App**

2. **Nhập password** ở field "Stream Password"

3. **Chọn vùng màn hình:**
   - Click button "📐 Chọn vùng màn hình"
   - Kéo chuột để chọn vùng cần stream
   - Nhấn ESC để hủy nếu cần

4. **Bắt đầu stream:**
   - Click "▶️ Bắt đầu Stream"
   - Status sẽ hiển thị "🔴 LIVE"

5. **Chia sẻ với khách:**
   - URL: `https://your-website.com/vi/viewer`
   - Password: (password bạn đã nhập)

### Cho Khách Hàng (Xem stream):

1. **Truy cập website:**
   - Vào menu "Live Viewer" hoặc URL trực tiếp

2. **Nhập password:**
   - Nhập password admin cung cấp
   - Click "Xem Stream"

3. **Xem stream:**
   - Video sẽ tự động phát
   - Click fullscreen nếu muốn
   - Chất lượng: 720p HD, độ trễ ~2-3 giây

---

## 🔧 Cấu Hình Nâng Cao

### Thay đổi Stream URL trong Remote App:

Edit `stream_manager.py`:
```python
class StreamManager:
    def __init__(self):
        # Thay đổi URL này nếu MediaMTX chạy trên VPS
        self.server_url = "rtmp://your-vps-ip:1935/live/hlbots"
```

### Tối ưu chất lượng stream:

Edit `stream_manager.py`:
```python
# Tăng bitrate cho chất lượng cao hơn
'-b:v', '3000k',  # Thay vì 2500k
'-maxrate', '4000k',

# Hoặc giảm để tiết kiệm bandwidth
'-b:v', '1500k',
'-maxrate', '2000k',
```

### Deploy lên Production:

**Option 1: Vercel (Website only)**
```bash
# Deploy Next.js
vercel --prod
```

**Option 2: VPS (Full stack)**
```bash
# 1. Setup MediaMTX trên VPS
# 2. Update STREAM_URL trong .env
# 3. Deploy Next.js
pm2 start npm --name "hlbots-web" -- start
```

---

## 🐛 Troubleshooting

### Stream không hiển thị:

1. **Kiểm tra MediaMTX:**
   ```bash
   # Xem log
   tail -f mediamtx.log
   
   # Test HLS stream
   curl http://localhost:8888/hlbots/index.m3u8
   ```

2. **Kiểm tra FFmpeg:**
   - Remote App có hiển thị error?
   - FFmpeg đã trong PATH?

3. **Kiểm tra firewall:**
   - Port 1935 (RTMP) mở?
   - Port 8888 (HLS) mở?

### Password không đúng:

- Kiểm tra file `Remote App/stream_config.json`
- Password có case-sensitive

### Độ trễ cao:

- Giảm `hlsSegmentDuration` trong mediamtx.yml
- Dùng WebRTC thay vì HLS (phức tạp hơn)

---

## 📊 System Requirements

**PC chạy Remote App:**
- CPU: i5/Ryzen 5 trở lên
- RAM: 8GB
- Upload: 5Mbps minimum

**VPS cho MediaMTX (optional):**
- 1 CPU core
- 1GB RAM
- 10Mbps bandwidth

**Bandwidth ước tính:**
- 1 viewer: ~2.5 Mbps
- 10 viewers: ~2.5 Mbps (MediaMTX relay 1 lần)

---

## 🎯 Next Steps

Sau khi test thành công, có thể:

1. **Recording:** Lưu stream để xem lại
2. **Multi-quality:** Adaptive bitrate streaming
3. **Chat:** Thêm chat box cho viewer
4. **Analytics:** Theo dõi số người xem
5. **CDN:** Dùng Cloudflare Stream cho scale lớn

---

**Mọi thắc mắc liên hệ Discord support!**
