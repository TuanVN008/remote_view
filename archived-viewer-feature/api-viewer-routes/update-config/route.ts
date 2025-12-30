import { NextRequest, NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export const runtime = 'nodejs';

export async function POST(request: NextRequest) {
  try {
    const { stream_id, password, region, enabled } = await request.json();

    if (!stream_id || !password || !region) {
      return NextResponse.json(
        { success: false, error: 'Missing required fields' },
        { status: 400 }
      );
    }

    const configPath = path.join(
      process.cwd(),
      'Remote App',
      'stream_config.json'
    );

    // Ensure directory exists
    const configDir = path.dirname(configPath);
    if (!fs.existsSync(configDir)) {
      fs.mkdirSync(configDir, { recursive: true });
    }

    // Load existing streams config or create new
    let allStreams: any = {};
    if (fs.existsSync(configPath)) {
      try {
        const existingData = fs.readFileSync(configPath, 'utf-8');
        allStreams = JSON.parse(existingData);
      } catch (e) {
        allStreams = {};
      }
    }

    // Update only this stream_id, don't overwrite others
    allStreams[stream_id] = {
      stream_id,
      password,
      region,
      enabled: enabled !== undefined ? enabled : false
    };

    fs.writeFileSync(configPath, JSON.stringify(allStreams, null, 2));

    console.log(`[Auto-Sync] Config updated from Remote App: stream_id=${stream_id}`);

    return NextResponse.json({ 
      success: true,
      message: 'Config synced successfully'
    });
  } catch (error) {
    console.error('Update config error:', error);
    return NextResponse.json(
      { success: false, error: String(error) },
      { status: 500 }
    );
  }
}
