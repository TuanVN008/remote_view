"""
Stream Manager - Quản lý FFmpeg streaming
"""
import subprocess
import threading
from screen_selector import StreamConfig


class StreamManager:
    def __init__(self):
        self.process = None
        self.is_streaming = False
        self.config = None
        
        # MediaMTX server URL will be set based on stream_id
        self.server_url = None
    
    def start_stream(self):
        """Bắt đầu streaming vùng màn hình đã chọn"""
        # Load config
        self.config = StreamConfig.load_config()
        
        if not self.config or not self.config.get('region'):
            raise ValueError("Chưa chọn vùng màn hình. Vui lòng chọn vùng trước.")
        
        region = self.config['region']
        stream_id = self.config.get('stream_id', 'default')
        
        # Build RTMP URL with stream_id
        self.server_url = f"rtmp://14.225.29.207:1935/live/{stream_id}"
        
        # FFmpeg command
        command = [
            'ffmpeg',

            # Input: Screen capture (Windows)
            '-f', 'gdigrab',
            '-framerate', '30',
            '-offset_x', str(region['x']),
            '-offset_y', str(region['y']),
            '-video_size', f"{region['width']}x{region['height']}",
            '-i', 'desktop',

            # Video encoding
            '-c:v', 'libx264',
            '-preset', 'veryfast',
            '-tune', 'zerolatency',
            '-b:v', '2500k',          # 2.5 Mbps
            '-maxrate', '3000k',
            '-bufsize', '6000k',
            '-pix_fmt', 'yuv420p',
            '-g', '60',               # GOP 2 seconds at 30fps

            # Bắt buộc chiều rộng/chiều cao chẵn để tránh lỗi libx264
            '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2',

            # No audio capture (avoid device errors)
            '-an',

            # Output: RTMP to MediaMTX
            '-f', 'flv',
            self.server_url
        ]
        
        # Start FFmpeg process
        try:
            self.process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW  # Hide console on Windows
            )
            
            self.is_streaming = True
            StreamConfig.update_status(True)
            
            # Monitor stderr in background thread
            def monitor_stderr():
                for line in self.process.stderr:
                    print(f"FFmpeg: {line.decode('utf-8', errors='ignore').strip()}")
            
            threading.Thread(target=monitor_stderr, daemon=True).start()
            
            return True
            
        except Exception as e:
            print(f"❌ Lỗi khi start stream: {e}")
            return False
    
    def stop_stream(self):
        """Dừng streaming"""
        if self.process:
            self.process.terminate()
            self.process.wait(timeout=5)
            self.process = None
            self.is_streaming = False
            StreamConfig.update_status(False)
            return True
        return False
    
    def get_status(self):
        """Lấy trạng thái stream"""
        return {
            'is_streaming': self.is_streaming,
            'has_config': self.config is not None,
            'region': self.config.get('region') if self.config else None
        }


# Test
if __name__ == '__main__':
    manager = StreamManager()
    
    print("Starting stream...")
    if manager.start_stream():
        print("✅ Stream started!")
        print("Press Enter to stop...")
        input()
        manager.stop_stream()
        print("✅ Stream stopped!")
    else:
        print("❌ Failed to start stream")
