'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Container from '@/components/ui/container';
import { type Dict } from '@/lib/i18n';
import { type Locale } from '@/lib/locales';

export default function ViewerLogin({
  dict,
  locale,
}: {
  dict: Dict;
  locale: Locale;
}) {
  const [streamId, setStreamId] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const router = useRouter();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const res = await fetch('/api/viewer/auth', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ streamId, password }),
      });

      const data = await res.json();

      if (res.ok && data.valid) {
        // Redirect to stream page with streamId in URL
        router.push(`/${locale}/viewer/stream?streamId=${encodeURIComponent(streamId)}`);
      } else {
        setError(data.error || 'Invalid credentials');
      }
    } catch (err) {
      setError('Connection error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 flex items-center justify-center p-4">
      <Container>
        <div className="max-w-md mx-auto">
          {/* Card */}
          <div className="bg-slate-900/50 backdrop-blur-xl border border-white/10 rounded-2xl p-8 shadow-2xl">
            {/* Icon */}
            <div className="w-20 h-20 mx-auto mb-6 bg-gradient-to-br from-cyan-500 to-blue-600 rounded-full flex items-center justify-center">
              <svg
                className="w-10 h-10 text-white"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"
                />
              </svg>
            </div>

            {/* Title */}
            <h1 className="text-3xl font-bold text-white text-center mb-2">
              🔴 Live Viewer
            </h1>
            <p className="text-white/60 text-center mb-8">
              {locale === 'vi'
                ? 'Nhập mật khẩu để xem stream trực tiếp'
                : 'Enter password to watch live stream'}
            </p>

            {/* Form */}
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label
                  htmlFor="streamId"
                  className="block text-sm font-medium text-white/80 mb-2"
                >
                  {locale === 'vi' ? 'Stream ID' : 'Stream ID'}
                </label>
                <input
                  id="streamId"
                  type="text"
                  value={streamId}
                  onChange={(e) => setStreamId(e.target.value)}
                  placeholder={
                    locale === 'vi'
                      ? 'VD: device1, camera_hcm...'
                      : 'e.g., device1, camera_hcm...'
                  }
                  className="w-full px-4 py-3 bg-slate-800/50 border border-white/10 rounded-lg text-white placeholder:text-white/40 focus:outline-none focus:border-cyan-500 focus:ring-2 focus:ring-cyan-500/20 transition"
                  required
                  disabled={loading}
                />
              </div>

              <div>
                <label
                  htmlFor="password"
                  className="block text-sm font-medium text-white/80 mb-2"
                >
                  {locale === 'vi' ? 'Mật khẩu' : 'Password'}
                </label>
                <input
                  id="password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder={
                    locale === 'vi'
                      ? 'Nhập mật khẩu...'
                      : 'Enter password...'
                  }
                  className="w-full px-4 py-3 bg-slate-800/50 border border-white/10 rounded-lg text-white placeholder:text-white/40 focus:outline-none focus:border-cyan-500 focus:ring-2 focus:ring-cyan-500/20 transition"
                  required
                  disabled={loading}
                />
              </div>

              {error && (
                <div className="bg-red-500/10 border border-red-500/50 rounded-lg p-3 text-red-400 text-sm">
                  {error}
                </div>
              )}

              <button
                type="submit"
                disabled={loading || !streamId || !password}
                className="w-full bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-600 hover:to-blue-700 text-white font-bold py-3 px-6 rounded-lg transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {loading ? (
                  <>
                    <svg
                      className="animate-spin h-5 w-5"
                      viewBox="0 0 24 24"
                    >
                      <circle
                        className="opacity-25"
                        cx="12"
                        cy="12"
                        r="10"
                        stroke="currentColor"
                        strokeWidth="4"
                        fill="none"
                      />
                      <path
                        className="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                      />
                    </svg>
                    {locale === 'vi' ? 'Đang xác thực...' : 'Verifying...'}
                  </>
                ) : (
                  <>
                    <svg
                      className="w-5 h-5"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M14 5l7 7m0 0l-7 7m7-7H3"
                      />
                    </svg>
                    {locale === 'vi' ? 'Xem Stream' : 'Watch Stream'}
                  </>
                )}
              </button>
            </form>

            {/* Footer */}
            <div className="mt-6 pt-6 border-t border-white/10">
              <p className="text-white/40 text-xs text-center">
                {locale === 'vi'
                  ? 'Liên hệ admin nếu bạn chưa có mật khẩu'
                  : 'Contact admin if you don\'t have a password'}
              </p>
            </div>
          </div>

          {/* Info Cards */}
          <div className="mt-6 grid grid-cols-2 gap-4">
            <div className="bg-slate-900/30 backdrop-blur border border-white/10 rounded-lg p-4 text-center">
              <div className="text-2xl mb-1">🔴</div>
              <div className="text-white/60 text-xs">
                {locale === 'vi' ? 'Trực tiếp' : 'Live'}
              </div>
            </div>
            <div className="bg-slate-900/30 backdrop-blur border border-white/10 rounded-lg p-4 text-center">
              <div className="text-2xl mb-1">📺</div>
              <div className="text-white/60 text-xs">720p HD</div>
            </div>
          </div>
        </div>
      </Container>
    </div>
  );
}
