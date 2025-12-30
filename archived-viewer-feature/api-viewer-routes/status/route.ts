import { NextRequest, NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export const runtime = 'nodejs';

export async function GET(request: NextRequest) {
  try {
    // Đọc stream config
    const configPath = path.join(
      process.cwd(),
      'Remote App',
      'stream_config.json'
    );

    if (!fs.existsSync(configPath)) {
      return NextResponse.json(
        { 
          online: false,
          message: 'Stream not configured'
        }
      );
    }

    const config = JSON.parse(fs.readFileSync(configPath, 'utf-8'));

    return NextResponse.json({
      online: config.enabled || false,
      region: config.region,
      timestamp: Date.now(),
    });
  } catch (error) {
    console.error('Status check error:', error);
    return NextResponse.json(
      { online: false, error: 'Server error' },
      { status: 500 }
    );
  }
}
