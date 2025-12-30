# Archived Viewer Feature

Thư mục này chứa các file và tính năng xem trực tiếp (Live Viewer) đã được loại bỏ khỏi dự án chính.

## Nội dung

### 1. app-viewer-pages/
Chứa các trang viewer từ `app/[locale]/viewer/`:
- `page.tsx` - Trang chính viewer
- `ViewerLogin.tsx` - Component đăng nhập viewer
- `stream/page.tsx` - Trang stream
- `stream/StreamPlayer.tsx` - Component phát stream

### 2. api-viewer-routes/
Chứa các API routes từ `app/api/viewer/`:
- `auth/route.ts` - API xác thực
- `check/route.ts` - API kiểm tra
- `status/route.ts` - API trạng thái
- `update-config/route.ts` - API cập nhật cấu hình

### 3. Các file cấu hình
- `stream_config.json` - File cấu hình stream
- `LIVE_VIEWER_SETUP.md` - Hướng dẫn cài đặt Live Viewer

## Ngày lưu trữ
30/12/2025

## Lý do
Loại bỏ tính năng Live Viewer khỏi dự án chính theo yêu cầu.
