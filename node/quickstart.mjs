#!/usr/bin/env node
/**
 * Zero-dependency Node.js 20+ quickstart for Lyria 4 API on BeatAPI.
 * Run: BEATAPI_API_KEY=sk-... node node/quickstart.mjs
 */
import crypto from 'node:crypto';
import { pollTask } from './poll.mjs';

const BASE_URL = (process.env.BEATAPI_BASE_URL || 'https://api.beatapi.io').replace(/\/+$/, '');
const API_KEY = (process.env.BEATAPI_API_KEY || '').trim();
const MODEL = (process.env.BEATAPI_MODEL || 'lyria-4').trim();

if (!API_KEY) {
  console.error('Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys');
  process.exit(1);
}

const payload = {
  model: MODEL,
  action: 'generate',
  prompt: 'City pop groove, warm analog synth bass, crisp funk guitar, shimmering electric piano, upbeat female vocal',
  lyrics:
    '[Verse 1]\nNeon reflections across the wet avenue\nMidnight train humming in indigo blue\n[Chorus]\nTurn up the radio, drive through the lights\nDancing on rooftops till morning arrives',
  title: 'Indigo Avenue',
  bpm: 112,
};

const res = await fetch(`${BASE_URL}/v1/audios/tasks`, {
  method: 'POST',
  headers: {
    Authorization: `Bearer ${API_KEY}`,
    'Content-Type': 'application/json',
    'Idempotency-Key': crypto.randomUUID(),
  },
  body: JSON.stringify(payload),
});

const created = await res.json();
if (!res.ok) {
  console.error('Create task failed:', res.status, JSON.stringify(created, null, 2));
  process.exit(1);
}

console.log('Created task:', created.data.id);
const finalTask = await pollTask(created.data.id, { apiKey: API_KEY, baseUrl: BASE_URL });
console.log(JSON.stringify(finalTask, null, 2));
