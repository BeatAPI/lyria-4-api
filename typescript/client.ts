/**
 * Zero-dependency TypeScript client for Lyria 4 API on BeatAPI.
 * Endpoint: POST https://api.beatapi.io/v1/audios/tasks
 * Poll:     GET  https://api.beatapi.io/v1/tasks/{task_id}
 */
export type LyriaModel = 'lyria-4' | 'lyria-3.5' | 'lyria-3-pro';
export type Lyria4Action = 'generate' | 'extend' | 'replace_section' | 'cover' | 'upload' | 'lyrics';

export interface LyriaGenerateRequest {
  model?: LyriaModel;
  action?: 'generate';
  prompt?: string;
  lyrics?: string;
  title?: string;
  bpm?: number;
  seed?: number;
  /** Only valid on lyria-3.5 and lyria-3-pro (1-240s). Do NOT send on lyria-4 generate. */
  duration?: number;
  callback_url?: string;
}

export interface LyriaExtendRequest {
  model?: LyriaModel;
  action: 'extend';
  source_task_id: string;
  audio_id?: string;
  prompt: string;
  continue_at: number;
  /** Seconds to add, max 164. */
  duration?: number;
  title?: string;
  seed?: number;
  callback_url?: string;
}

export interface LyriaReplaceSectionRequest {
  model?: LyriaModel;
  action: 'replace_section';
  source_task_id: string;
  audio_id?: string;
  prompt: string;
  section_start: number;
  section_end: number;
  title?: string;
  seed?: number;
  callback_url?: string;
}

export interface LyriaCoverRequest {
  model?: 'lyria-4';
  action: 'cover';
  source_task_id: string;
  audio_id?: string;
  prompt: string;
  /** 0-1, default 0.5 */
  strength?: number;
  title?: string;
  seed?: number;
  callback_url?: string;
}

export interface LyriaUploadRequest {
  model?: 'lyria-4';
  action: 'upload';
  /** Public HTTPS URL to an instrumental-only audio file (no vocals yet). */
  audio_url: string;
  callback_url?: string;
}

export interface LyriaLyricsRequest {
  model?: LyriaModel;
  action: 'lyrics';
  /** Max 3,000 characters. */
  prompt: string;
  callback_url?: string;
}

export type LyriaTaskRequest =
  | LyriaGenerateRequest
  | LyriaExtendRequest
  | LyriaReplaceSectionRequest
  | LyriaCoverRequest
  | LyriaUploadRequest
  | LyriaLyricsRequest;

export interface LyriaTrack {
  id?: string;
  audio_url?: string;
  image_url?: string;
  lyrics?: string;
  duration?: number;
}

export interface BeatApiAudioTask {
  id: string;
  status: 'pending' | 'queued' | 'processing' | 'running' | 'submitted' | 'succeeded' | 'failed' | 'canceled' | string;
  model?: string;
  poll_after_seconds?: number;
  output?: {
    url?: string;
    media?: Array<{ url?: string; mime_type?: string; content_type?: string }>;
    tracks?: LyriaTrack[];
    data?: Record<string, unknown>;
  } | null;
  usage?: Record<string, unknown>;
  error?: { code?: string; message?: string } | null;
}

export class BeatApiLyriaClient {
  private readonly baseUrl: string;
  private readonly apiKey: string;

  constructor(options?: { apiKey?: string; baseUrl?: string }) {
    this.apiKey = (options?.apiKey ?? process.env.BEATAPI_API_KEY ?? '').trim();
    this.baseUrl = (options?.baseUrl ?? process.env.BEATAPI_BASE_URL ?? 'https://api.beatapi.io').replace(/\/+$/, '');
    if (!this.apiKey) {
      throw new Error('Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys');
    }
  }

  async createTask(request: LyriaTaskRequest, idempotencyKey?: string): Promise<BeatApiAudioTask> {
    const model: LyriaModel = request.model ?? 'lyria-4';
    const action = request.action ?? 'generate';
    if (model === 'lyria-4' && action === 'generate' && 'duration' in request && request.duration !== undefined) {
      throw new Error('duration is not accepted on lyria-4 generate; omit duration.');
    }
    if ((action === 'cover' || action === 'upload') && model !== 'lyria-4') {
      throw new Error(`action "${action}" is exclusive to model lyria-4.`);
    }
    const payload = { model, ...request };
    const res = await fetch(`${this.baseUrl}/v1/audios/tasks`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json',
        'Idempotency-Key': idempotencyKey ?? crypto.randomUUID(),
        'User-Agent': 'beatapi-lyria-4-ts/1.0.0',
      },
      body: JSON.stringify(payload),
    });
    const json = (await res.json()) as { data?: BeatApiAudioTask; error?: { message?: string } };
    if (!res.ok || !json.data) {
      throw new Error(json.error?.message ?? `BeatAPI HTTP ${res.status}`);
    }
    return json.data;
  }

  async getTask(taskId: string): Promise<BeatApiAudioTask> {
    const res = await fetch(`${this.baseUrl}/v1/tasks/${encodeURIComponent(taskId.trim())}`, {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${this.apiKey}`,
        'User-Agent': 'beatapi-lyria-4-ts/1.0.0',
      },
    });
    const json = (await res.json()) as { data?: BeatApiAudioTask; error?: { message?: string } };
    if (!res.ok || !json.data) {
      throw new Error(json.error?.message ?? `BeatAPI HTTP ${res.status}`);
    }
    return json.data;
  }

  async waitForTask(taskId: string, timeoutSeconds = 600): Promise<BeatApiAudioTask> {
    const deadline = Date.now() + timeoutSeconds * 1000;
    let latest = await this.getTask(taskId);
    while (!['succeeded', 'failed', 'canceled'].includes(latest.status)) {
      if (Date.now() >= deadline) {
        throw new Error(`Task ${taskId} still ${latest.status} after ${timeoutSeconds}s`);
      }
      const waitSec = Math.max(3, Math.min(15, Number(latest.poll_after_seconds) || 5));
      await new Promise((resolve) => setTimeout(resolve, waitSec * 1000));
      latest = await this.getTask(taskId);
    }
    return latest;
  }
}
