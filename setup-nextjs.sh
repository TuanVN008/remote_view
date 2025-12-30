#!/bin/bash
# Script setup Next.js app với viewer pages
# Chạy sau khi đã deploy MediaMTX

set -e

echo "================================"
echo "📦 SETUP NEXT.JS VIEWER APP"
echo "================================"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Kiểm tra thư mục dự án Next.js
read -p "Nhập đường dẫn đến dự án Next.js (ví dụ: /var/www/hlbots-next): " NEXTJS_DIR

if [ ! -d "$NEXTJS_DIR" ]; then
    echo -e "${YELLOW}Thư mục không tồn tại. Tạo mới Next.js project...${NC}"
    mkdir -p $(dirname $NEXTJS_DIR)
    cd $(dirname $NEXTJS_DIR)
    npx create-next-app@latest $(basename $NEXTJS_DIR) --typescript --tailwind --app --no-src-dir
fi

cd $NEXTJS_DIR

# Copy viewer files từ archived-viewer-feature
REPO_DIR="/var/www/hlbots-viewer"

echo -e "\n${YELLOW}[1/5] Copy viewer pages...${NC}"
mkdir -p app/\[locale\]/viewer/stream
cp -r $REPO_DIR/archived-viewer-feature/app-viewer-pages/* app/\[locale\]/viewer/ 2>/dev/null || true

echo -e "\n${YELLOW}[2/5] Copy API routes...${NC}"
mkdir -p app/api/viewer
cp -r $REPO_DIR/archived-viewer-feature/api-viewer-routes/* app/api/viewer/ 2>/dev/null || true

echo -e "\n${YELLOW}[3/5] Tạo thư mục Remote App cho stream_config.json...${NC}"
mkdir -p "Remote App"
echo '{}' > "Remote App/stream_config.json"

echo -e "\n${YELLOW}[4/5] Cài đặt dependencies...${NC}"
npm install hls.js

# Tạo .env.local
VPS_IP=$(hostname -I | awk '{print $1}')
cat > .env.local <<EOF
# Stream configuration
STREAM_URL=http://$VPS_IP:8888/live/{stream_id}/index.m3u8
NEXT_PUBLIC_STREAM_URL=http://$VPS_IP:8888/live/{stream_id}/index.m3u8
EOF

echo -e "\n${YELLOW}[5/5] Build và start Next.js app...${NC}"
npm install
npm run build

# Stop nếu đang chạy
pm2 delete hlbots-viewer 2>/dev/null || true

# Start với PM2
pm2 start npm --name "hlbots-viewer" -- start
pm2 save
pm2 startup

echo -e "\n${GREEN}================================${NC}"
echo -e "${GREEN}✅ NEXT.JS APP ĐÃ SẴN SÀNG!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo "🌐 Truy cập: http://$VPS_IP:3000/vi/viewer"
echo "📊 PM2 Status: pm2 status"
echo "📝 View Logs: pm2 logs hlbots-viewer"
