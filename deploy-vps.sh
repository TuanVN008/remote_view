#!/bin/bash
# Script deploy HLBots Live Viewer lên VPS Ubuntu
# Chạy với quyền root: sudo bash deploy-vps.sh

set -e

echo "================================"
echo "🚀 HLBOTS LIVE VIEWER DEPLOYMENT"
echo "================================"

# Màu sắc
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# VPS IP - Thay đổi theo IP của bạn
VPS_IP=$(hostname -I | awk '{print $1}')
echo -e "${GREEN}VPS IP: $VPS_IP${NC}"

# 1. Cập nhật hệ thống
echo -e "\n${YELLOW}[1/7] Cập nhật hệ thống...${NC}"
apt update && apt upgrade -y

# 2. Cài đặt Node.js 18
echo -e "\n${YELLOW}[2/7] Cài đặt Node.js 18...${NC}"
if ! command -v node &> /dev/null; then
    curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
    apt install -y nodejs
fi
echo "Node version: $(node --version)"
echo "NPM version: $(npm --version)"

# 3. Cài đặt PM2
echo -e "\n${YELLOW}[3/7] Cài đặt PM2...${NC}"
if ! command -v pm2 &> /dev/null; then
    npm install -g pm2
fi

# 4. Cài đặt FFmpeg (cần cho streaming)
echo -e "\n${YELLOW}[4/7] Cài đặt FFmpeg...${NC}"
if ! command -v ffmpeg &> /dev/null; then
    apt install -y ffmpeg
fi

# 5. Clone repository
echo -e "\n${YELLOW}[5/7] Clone repository...${NC}"
REPO_DIR="/var/www/hlbots-viewer"
if [ -d "$REPO_DIR" ]; then
    echo "Repository đã tồn tại, đang pull updates..."
    cd $REPO_DIR
    git pull
else
    mkdir -p /var/www
    cd /var/www
    git clone https://github.com/TuanVN008/remote_view.git hlbots-viewer
    cd hlbots-viewer
fi

# 6. Setup MediaMTX
echo -e "\n${YELLOW}[6/7] Setup MediaMTX Server...${NC}"
MEDIAMTX_DIR="/opt/mediamtx"
if [ ! -d "$MEDIAMTX_DIR" ]; then
    mkdir -p $MEDIAMTX_DIR
    cd $MEDIAMTX_DIR
    wget https://github.com/bluenviron/mediamtx/releases/download/v1.5.0/mediamtx_v1.5.0_linux_amd64.tar.gz
    tar -xzf mediamtx_v1.5.0_linux_amd64.tar.gz
    rm mediamtx_v1.5.0_linux_amd64.tar.gz
    chmod +x mediamtx
fi

# Tạo MediaMTX config
cat > $MEDIAMTX_DIR/mediamtx.yml <<'EOF'
logLevel: info
logDestinations: [stdout]

# API
api: yes
apiAddress: :9997

# RTMP input (nhận stream từ FFmpeg)
rtmp: yes
rtmpAddress: :1935

# HLS output (phát cho web browser)
hls: yes
hlsAddress: :8888
hlsAlwaysRemux: yes
hlsVariant: lowLatency
hlsSegmentCount: 7
hlsSegmentDuration: 1s
hlsPartDuration: 200ms

# WebRTC (optional - lower latency)
webrtc: yes
webrtcAddress: :8889
webrtcICEServers: []

# Paths - hỗ trợ multiple streams
paths:
  live:
    source: publisher
EOF

# Start MediaMTX với PM2
echo "Starting MediaMTX..."
cd $MEDIAMTX_DIR
pm2 delete mediamtx 2>/dev/null || true
pm2 start ./mediamtx --name mediamtx
pm2 save

# 7. Cấu hình Firewall
echo -e "\n${YELLOW}[7/7] Cấu hình Firewall...${NC}"
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 3000/tcp
ufw allow 1935/tcp
ufw allow 8888/tcp
ufw allow 8889/tcp
ufw --force enable

echo -e "\n${GREEN}================================${NC}"
echo -e "${GREEN}✅ DEPLOYMENT HOÀN TẤT!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo -e "${YELLOW}📝 Thông tin quan trọng:${NC}"
echo "- VPS IP: $VPS_IP"
echo "- MediaMTX RTMP: rtmp://$VPS_IP:1935/live/{stream_id}"
echo "- MediaMTX HLS: http://$VPS_IP:8888/live/{stream_id}/index.m3u8"
echo "- MediaMTX API: http://$VPS_IP:9997"
echo ""
echo -e "${YELLOW}🔧 Bước tiếp theo:${NC}"
echo "1. Cài đặt Next.js app (nếu có):"
echo "   cd /var/www/hlbots-viewer"
echo "   npm install"
echo "   npm run build"
echo "   pm2 start npm --name hlbots-viewer -- start"
echo ""
echo "2. Cập nhật Remote App trên PC Windows:"
echo "   - Sửa stream_manager.py: self.server_url = 'rtmp://$VPS_IP:1935/live/{stream_id}'"
echo ""
echo "3. Kiểm tra services:"
echo "   pm2 status"
echo "   pm2 logs mediamtx"
echo ""
echo -e "${GREEN}🎉 Chúc bạn deploy thành công!${NC}"
