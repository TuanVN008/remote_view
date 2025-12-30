# 🚀 Hướng dẫn Deploy lên VPS Ubuntu

## 📋 Yêu cầu
- VPS Ubuntu 20.04+
- RAM: 2GB+
- SSH access với quyền root

## 🎯 Bước 1: Upload scripts lên VPS

Trên máy local (Windows PowerShell):

```powershell
# Upload script deploy
scp deploy-vps.sh root@YOUR_VPS_IP:/root/
scp setup-nextjs.sh root@YOUR_VPS_IP:/root/
```

## 🎯 Bước 2: Deploy trên VPS

SSH vào VPS và chạy:

```bash
# Đăng nhập VPS
ssh root@YOUR_VPS_IP

# Cấp quyền thực thi
chmod +x /root/deploy-vps.sh
chmod +x /root/setup-nextjs.sh

# Chạy script deploy
bash /root/deploy-vps.sh
```

Script này sẽ:
- ✅ Cài Node.js 18
- ✅ Cài PM2
- ✅ Cài FFmpeg
- ✅ Clone repository từ GitHub
- ✅ Cài và chạy MediaMTX server
- ✅ Cấu hình firewall

## 🎯 Bước 3: Setup Next.js App (nếu có)

```bash
# Chạy script setup Next.js
bash /root/setup-nextjs.sh
```

Hoặc nếu bạn chỉ dùng MediaMTX mà không có Next.js web:

```bash
# Tạo thư mục để lưu stream_config.json
mkdir -p /var/www/hlbots-viewer/"Remote App"
echo '{}' > /var/www/hlbots-viewer/"Remote App"/stream_config.json
```

## 🎯 Bước 4: Cập nhật Remote App trên PC Windows

Sửa file `Remote App/stream_manager.py`:

```python
# Thay đổi dòng này (khoảng dòng 32):
# Cũ:
self.server_url = f"rtmp://14.225.29.207:1935/live/{stream_id}"

# Mới - thay YOUR_VPS_IP bằng IP thực của VPS:
self.server_url = f"rtmp://YOUR_VPS_IP:1935/live/{stream_id}"
```

Sửa file `Remote App/screen_selector.py`:

```python
# Thay đổi dòng này (khoảng dòng 144):
# Cũ:
VPS_URL = "http://14.225.29.207:3000/api/viewer/update-config"

# Mới - thay YOUR_VPS_IP bằng IP thực của VPS:
VPS_URL = "http://YOUR_VPS_IP:3000/api/viewer/update-config"
```

## 🎯 Bước 5: Test Stream

### Trên PC Windows:
1. Mở Remote App
2. Nhập Stream ID (vd: `device1`)
3. Nhập password
4. Click "Chọn vùng màn hình"
5. Click "Bắt đầu Stream"

### Kiểm tra trên VPS:
```bash
# Xem logs MediaMTX
pm2 logs mediamtx

# Kiểm tra stream đang chạy
curl http://localhost:9997/v3/paths/list
```

### Xem stream trên browser:
- Nếu có Next.js: `http://YOUR_VPS_IP:3000/vi/viewer`
- Hoặc test trực tiếp HLS: `http://YOUR_VPS_IP:8888/live/device1/index.m3u8`

## 📊 Quản lý Services

```bash
# Xem trạng thái
pm2 status

# Xem logs
pm2 logs mediamtx
pm2 logs hlbots-viewer

# Restart
pm2 restart mediamtx
pm2 restart hlbots-viewer

# Stop
pm2 stop mediamtx
pm2 stop hlbots-viewer

# Xem thông tin chi tiết
pm2 show mediamtx
```

## 🔧 Troubleshooting

### MediaMTX không nhận stream:
```bash
# Kiểm tra port RTMP
netstat -tlnp | grep 1935

# Kiểm tra firewall
ufw status

# Restart MediaMTX
pm2 restart mediamtx
```

### Stream bị lag hoặc không mượt:
```bash
# Kiểm tra CPU/RAM
htop

# Kiểm tra bandwidth
iftop
```

### Remote App không connect được:
1. Kiểm tra IP VPS trong code
2. Kiểm tra firewall VPS có mở port 1935
3. Kiểm tra MediaMTX có đang chạy: `pm2 status`

## 🌐 Setup Domain và SSL (Optional)

### Cài Nginx:
```bash
apt install -y nginx
```

### Config Nginx:
```bash
nano /etc/nginx/sites-available/hlbots
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Next.js
    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # HLS streams
    location /live/ {
        proxy_pass http://localhost:8888/live/;
        add_header Access-Control-Allow-Origin *;
        add_header Cache-Control no-cache;
    }
}
```

```bash
# Enable site
ln -s /etc/nginx/sites-available/hlbots /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx

# Cài SSL với Let's Encrypt
apt install -y certbot python3-certbot-nginx
certbot --nginx -d your-domain.com
```

## 📝 Port Summary

| Service | Port | Protocol | Mô tả |
|---------|------|----------|-------|
| SSH | 22 | TCP | SSH access |
| HTTP | 80 | TCP | Nginx/Web |
| HTTPS | 443 | TCP | Nginx/Web SSL |
| Next.js | 3000 | TCP | Web app |
| RTMP | 1935 | TCP | Stream input từ FFmpeg |
| HLS | 8888 | TCP | Stream output cho browser |
| WebRTC | 8889 | TCP | Low latency stream |
| MediaMTX API | 9997 | TCP | MediaMTX management |

## 🎉 Hoàn tất!

Sau khi deploy xong, hệ thống của bạn sẽ:
- ✅ Nhận stream RTMP từ Remote App trên PC Windows
- ✅ Chuyển đổi sang HLS để phát trên web
- ✅ Hỗ trợ nhiều streams đồng thời với stream_id khác nhau
- ✅ Tự động khởi động lại khi VPS reboot (PM2)
