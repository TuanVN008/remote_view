import { NextRequest, NextResponse } from 'next/server';
import { cookies } from 'next/headers';
import fs from 'fs';
import path from 'path';

export const runtime = 'nodejs';

export async function GET(request: NextRequest) {
  try {
    // Check auth cookie
    const cookieStore = await cookies();
    const authCookie = cookieStore.get('viewer_auth');

    if (!authCookie) {
      return NextResponse.json(
        { authenticated: false, error: 'Not authenticated' },
        { status: 401 }
      );
    }

    // Parse auth data
    let streamId: string;
    let password: string;
    try {
      const authData = JSON.parse(authCookie.value);
      streamId = authData.streamId;
      password = authData.password;
    } catch {
      return NextResponse.json(
        { authenticated: false, error: 'Invalid session' },
        { status: 401 }
      );
    }

    // Verify credentials still valid
    const configPath = path.join(
      process.cwd(),
      'Remote App',
      'stream_config.json'
    );

    if (!fs.existsSync(configPath)) {
      return NextResponse.json(
        { authenticated: false, error: 'Stream config not found' },
        { status: 404 }
      );
    }

    const allStreams = JSON.parse(fs.readFileSync(configPath, 'utf-8'));
    const config = allStreams[streamId];

    if (!config || config.password !== password) {
      return NextResponse.json(
        { authenticated: false, error: 'Invalid session' },
        { status: 401 }
      );
    }

    // Return stream info with streamId-based URL
    const hostHeader = request.headers.get('host') || '14.225.29.207:3000';
    const host = hostHeader.split(':')[0];
    const streamUrl = `http://${host}:8888/live/${streamId}/index.m3u8`;
    
    return NextResponse.json({
      authenticated: true,
      streamUrl: streamUrl,
      streamId: streamId,
      region: config.region,
      enabled: config.enabled,
    });
  } catch (error) {
    console.error('Check auth error:', error);
    return NextResponse.json(
      { authenticated: false, error: 'Server error' },
      { status: 500 }
    );
  }
}
