import assert from 'node:assert/strict';
import test from 'node:test';
import { estimateLyriaCost } from '../scripts/estimate-cost.mjs';

test('estimates full Lyria 4 multi-action workflow accurately', () => {
  const res = estimateLyriaCost({
    model: 'lyria-4',
    lyrics: 1,
    generate: 2,
    cover: 1,
    extend: 1,
    replace_section: 1,
    upload: 1,
  });
  assert.equal(res.breakdown_usd.lyrics, 0.02);
  assert.equal(res.breakdown_usd.generate, 0.16);
  assert.equal(res.breakdown_usd.cover, 0.08);
  assert.equal(res.breakdown_usd.extend, 0.08);
  assert.equal(res.breakdown_usd.replace_section, 0.08);
  assert.equal(res.breakdown_usd.upload, 0.01);
  assert.equal(res.total_usd, 0.43);
});

test('estimates Lyria 3.5 pricing and rejects Lyria 4 exclusive actions', () => {
  const res = estimateLyriaCost({ model: 'lyria-3.5', generate: 2, lyrics: 1 });
  assert.equal(res.total_usd, 0.16);
  assert.throws(() => estimateLyriaCost({ model: 'lyria-3.5', cover: 1 }), /Lyria 4 exclusive/);
  assert.throws(() => estimateLyriaCost({ model: 'lyria-3-pro', upload: 1 }), /Lyria 4 exclusive/);
});
