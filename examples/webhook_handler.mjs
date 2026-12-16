#!/usr/bin/env node
/**
 * Minimal zero-dependency webhook receiver for BeatAPI Lyria 4 task callbacks.
 * Run: PORT=8787 BEATAPI_WEBHOOK_SECRET=whsec_... node examples/webhook_handler.mjs
 */
import crypto from 'node:crypto';
import http from 'node:http';

const PORT = Number(process.env.PORT || 8787);
const SECRET = (process.env.BEATAPI_WEBHOOK_SECRET || '').trim();

function verifySignature(rawBody, signatureHeader) {
  if (!SECRET) return true;
  if (!signatureHeader) return false;
  const expected = crypto.createHmac('sha256', SECRET).update(rawBody).digest('hex');
  const provided = signatureHeader.replace(/^sha256=/, '').trim();
  const a = Buffer.from(expected, 'utf8');
  const b = Buffer.from(provided, 'utf8');
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

const server = http.createServer(async (req, res) => {
  if (req.method === 'GET' && req.url === '/health') {
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ status: 'ok' }));
    return;
  }
  if (req.method === 'POST' && req.url === '/webhook/beatapi') {
    const chunks = [];
    for await (const c of req) chunks.push(c);
    const raw = Buffer.concat(chunks).toString('utf8');
    const sig = req.headers['x-beatapi-signature'] || '';
    if (!verifySignature(raw, String(sig))) {
      res.writeHead(401, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ error: 'Invalid webhook signature' }));
      return;
    }
    const event = JSON.parse(raw || '{}');
    console.log('[beatapi-webhook]', JSON.stringify({ event: event.event, task_id: event.data?.id, status: event.data?.status }));
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ received: true }));
    return;
  }
  res.writeHead(404, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ error: 'Not found' }));
});

if (import.meta.url === `file://${process.argv[1]}`) {
  server.listen(PORT, () => console.log(`BeatAPI Lyria 4 webhook listener on http://127.0.0.1:${PORT}/webhook/beatapi`));
}
