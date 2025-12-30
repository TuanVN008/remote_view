'use client';

import { useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import Hls from 'hls.js';
import { type Dict } from '@/lib/i18n';
import { type Locale } from '@/lib/locales';

export default function StreamPlayer({
  dict,
  locale,
}: {
  dict: Dict;
  locale: Locale;
}) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const hlsRef = useRef<Hls | null>(null);
  const [status, setStatus] = useState<'connecting' | 'live' | 'offline'>('connecting');
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [streamInfo, setStreamInfo] = useState<any>(null);
  const router = useRouter();

  useEffect(() => {
    // Check auth
    const checkAuth = async () => {
      try {
        const res = await fetch('/api/viewer/check');
        if (!res.ok) {
          router.push(`/${locale}/viewer`);
          return;
        }
        
        const data = await res.json();
        setStreamInfo(data);
      } catch (err) {
        router.push(`/${locale}/viewer`);
      }
    };

    checkAuth();
  }, [locale, router]);

  useEffect(() => {
    if (!videoRef.current || !streamInfo) return;

    const video = videoRef.current;
    
    // MediaMTX HLS stream URL (default aligns with RTMP path live/hlbots)
    const streamUrl = streamInfo.streamUrl || 'http://localhost:8888/live/hlbots/index.m3u8';

    if (Hls.isSupported()) {
      // Create HLS instance
      const hls = new Hls({
        lowLatencyMode: true,
        backBufferLength: 90,
        maxBufferLength: 30,
        maxMaxBufferLength: 60,
        enableWorker: true,
        manifestLoadingTimeOut: 10000,
        manifestLoadingMaxRetry: 3,
      });

      hlsRef.current = hls;

      hls.loadSource(streamUrl);
      hls.attachMedia(video);

      hls.on(Hls.Events.MANIFEST_PARSED, () => {
        video.play().catch((e) => {
          console.log('Autoplay blocked:', e);
        });
        setStatus('live');
      });

      hls.on(Hls.Events.ERROR, (event, data) => {
        console.error('HLS error:', data);
        
        if (data.fatal) {
          switch (data.type) {
            case Hls.ErrorTypes.NETWORK_ERROR:
              setStatus('offline');
              // Try to recover
              setTimeout(() => {
                console.log('Attempting to recover from network error...');
                hls.loadSource(streamUrl);
              }, 3000);
              break;
            case Hls.ErrorTypes.MEDIA_ERROR:
              console.log('Recovering from media error...');
              hls.recoverMediaError();
              break;
            default:
              setStatus('offline');
              hls.destroy();
              break;
          }
        }
      });

      return () => {
        hls.destroy();
      };
    } else if (video.canPlayType('application/vnd.apple.mpegurl')) {
      // Safari native HLS support
      video.src = streamUrl;
      video.addEventListener('loadedmetadata', () => {
        video.play();
        setStatus('live');
      });
      
      video.addEventListener('error', () => {
        setStatus('offline');
      });
    } else {
      setStatus('offline');
    }
  }, [streamInfo]);

  const toggleFullscreen = () => {
    if (!videoRef.current) return;

    if (!document.fullscreenElement) {
      videoRef.current.requestFullscreen();
      setIsFullscreen(true);
    } else {
      document.exitFullscreen();
      setIsFullscreen(false);
    }
  };

  useEffect(() => {
    const handleFullscreenChange = () => {
      setIsFullscreen(!!document.fullscreenElement);
    };

    document.addEventListener('fullscreenchange', handleFullscreenChange);
    return () => {
      document.removeEventListener('fullscreenchange', handleFullscreenChange);
    };
  }, []);

  return (
    <div className="min-h-screen bg-black flex flex-col">
      {/* Header */}
      <header className="bg-slate-950/80 backdrop-blur border-b border-white/10 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button
              onClick={() => router.push(`/${locale}`)}
              className="text-white/60 hover:text-white transition"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
              </svg>
            </button>
            <h1 className="text-white text-lg font-bold">
              {locale === 'vi' ? 'Xem Trực Tiếp' : 'Live Stream'}
            </h1>
          </div>

          <div className="flex items-center gap-4">
            {/* Status Badge */}
            <div
              className={`px-4 py-1.5 rounded-full font-bold text-sm flex items-center gap-2 ${
                status === 'live'
                  ? 'bg-red-500 text-white'
                  : status === 'connecting'
                  ? 'bg-yellow-500 text-black'
                  : 'bg-gray-500 text-white'
              }`}
            >
              <span
                className={`w-2 h-2 rounded-full ${
                  status === 'live' ? 'bg-white animate-pulse' : 'bg-white/50'
                }`}
              />
              {status === 'live'
                ? locale === 'vi' ? 'ĐANG PHÁT' : 'LIVE'
                : status === 'connecting'
                ? locale === 'vi' ? 'Đang kết nối...' : 'Connecting...'
                : locale === 'vi' ? 'Offline' : 'Offline'}
            </div>
          </div>
        </div>
      </header>

      {/* Video Player */}
      <div className="flex-1 flex items-center justify-center bg-black">
        <div className="w-full max-w-7xl px-4 py-8">
          <div className="relative rounded-lg overflow-hidden shadow-2xl bg-slate-900">
            <video
              ref={videoRef}
              controls
              autoPlay
              muted
              playsInline
              className="w-full aspect-video bg-black"
            />

            {/* Fullscreen Button Overlay */}
            {!isFullscreen && (
              <button
                onClick={toggleFullscreen}
                className="absolute bottom-4 right-4 bg-black/50 hover:bg-black/70 text-white p-2 rounded-lg transition"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4" />
                </svg>
              </button>
            )}

            {/* Loading/Offline Overlay */}
            {status !== 'live' && (
              <div className="absolute inset-0 flex items-center justify-center bg-slate-900/90">
                <div className="text-center">
                  {status === 'connecting' ? (
                    <>
                      <div className="w-16 h-16 mx-auto mb-4 border-4 border-cyan-500 border-t-transparent rounded-full animate-spin" />
                      <p className="text-white text-lg">
                        {locale === 'vi' ? 'Đang kết nối...' : 'Connecting...'}
                      </p>
                    </>
                  ) : (
                    <>
                      <svg className="w-16 h-16 mx-auto mb-4 text-white/40" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18.364 5.636a9 9 0 010 12.728m0 0l-2.829-2.829m2.829 2.829L21 21M15.536 8.464a5 5 0 010 7.072m0 0l-2.829-2.829m-4.243 2.829a4.978 4.978 0 01-1.414-2.83m-1.414 5.658a9 9 0 01-2.167-9.238m7.824 2.167a1 1 0 111.414 1.414m-1.414-1.414L3 3m8.293 8.293l1.414 1.414" />
                      </svg>
                      <p className="text-white text-lg mb-2">
                        {locale === 'vi' ? 'Stream không khả dụng' : 'Stream Offline'}
                      </p>
                      <p className="text-white/60 text-sm">
                        {locale === 'vi' ? 'Vui lòng thử lại sau' : 'Please try again later'}
                      </p>
                    </>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Footer Info */}
      <footer className="bg-slate-950/80 backdrop-blur border-t border-white/10 py-3">
        <div className="max-w-7xl mx-auto px-4 flex flex-wrap items-center justify-between gap-4 text-sm text-white/60">
          <div className="flex items-center gap-6">
            <span className="flex items-center gap-2">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              720p HD
            </span>
            <span className="flex items-center gap-2">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
              {locale === 'vi' ? 'Độ trễ: ~2-3s' : 'Latency: ~2-3s'}
            </span>
          </div>
          <span>HLBots Live Viewer</span>
        </div>
      </footer>
    </div>
  );
}
