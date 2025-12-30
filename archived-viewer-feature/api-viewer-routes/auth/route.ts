import { NextRequest, NextResponse } from 'next/server';
import { cookies } from 'next/headers';
import fs from 'fs';
import path from 'path';

export const runtime = 'nodejs';

export async function POST(request: NextRequest) {
  try {
    // Parse body safely (handle empty or malformed JSON)
    let streamId: string | undefined;
    let password: string | undefined;
    try {
      const contentType = request.headers.get('content-type') || '';
      if (contentType.includes('application/json')) {
        const body = await request.text();
        if (body && body.trim().length > 0) {
          const parsed = JSON.parse(body);
          streamId = parsed.streamId;
          password = parsed.password;
        }
      } else if (contentType.includes('application/x-www-form-urlencoded')) {
        const form = await request.formData();
        streamId = String(form.get('streamId') || '');
        password = String(form.get('password') || '');
      } else {
        // Attempt generic JSON parse fallback
        const body = await request.text();
        if (body && body.trim().length > 0) {
          const parsed = JSON.parse(body);
          streamId = parsed.streamId;
          password = parsed.password;
        }
      }
    } catch (e) {
      // Ignore parse error; will validate below and return 400
    }

    if (!streamId || !password) {
      return NextResponse.json(
        { valid: false, error: 'Stream ID and password required' },
        { status: 400 }
      );
    }

    // Đọc stream config từ Remote App
    const configPath = path.join(
      process.cwd(),
      'Remote App',
      'stream_config.json'
    );

    // Kiểm tra file tồn tại
    if (!fs.existsSync(configPath)) {
      return NextResponse.json(
        { 
          valid: false, 
          error: 'Stream not configured. Please set up stream in Remote App first.' 
        },
        { status: 404 }
      );
    }

    const allStreams = JSON.parse(fs.readFileSync(configPath, 'utf-8'));
    const config = allStreams[streamId];

    // Check if this streamId exists
    if (!config) {
      return NextResponse.json(
        { valid: false, error: 'Stream ID not found' },
        { status: 404 }
      );
    }

    // Verify password
    if (config.password !== password) {
      return NextResponse.json(
        { valid: false, error: 'Invalid password' },
        { status: 401 }
      );
    }

    // Check if stream is enabled
    if (!config.enabled) {
      return NextResponse.json(
        { 
          valid: false, 
          error: 'Stream is offline. Please start streaming from Remote App.' 
        },
        { status: 503 }
      );
    }

    // Set auth cookie
    const response = NextResponse.json({ 
      valid: true,
      streamId: streamId,
      message: 'Authentication successful'
    });

    // Cookie expires in 24 hours
    const cookieStore = await cookies();
    cookieStore.set('viewer_auth', JSON.stringify({ streamId, password }), {
      httpOnly: true,
      secure: false, // Allow HTTP for development/VPS without HTTPS
      maxAge: 86400, // 24 hours
      path: '/',
      sameSite: 'lax', // Changed from strict to lax for HTTP compatibility
    });

    return response;
  } catch (error) {
    console.error('Auth error:', error);
    return NextResponse.json(
      { valid: false, error: 'Server error' },
      { status: 500 }
    );
  }
}
