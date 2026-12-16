/**
 * Offline USD cost estimator for BeatAPI Lyria 4, Lyria 3.5, and Lyria 3 Pro.
 * Verified flat per-call pricing (2026-12-16):
 *   lyria-4:     generate $0.08 | extend $0.08 | replace_section $0.08 | cover $0.08 | upload $0.01 | lyrics $0.02
 *   lyria-3.5 / lyria-3-pro: generate $0.07 | extend $0.07 | replace_section $0.07 | lyrics $0.02
 */

export const LYRIA_RATES_USD = {
  'lyria-4': {
    generate: 0.08,
    extend: 0.08,
    replace_section: 0.08,
    cover: 0.08,
    upload: 0.01,
    lyrics: 0.02,
  },
  'lyria-3.5': {
    generate: 0.07,
    extend: 0.07,
    replace_section: 0.07,
    lyrics: 0.02,
  },
  'lyria-3-pro': {
    generate: 0.07,
    extend: 0.07,
    replace_section: 0.07,
    lyrics: 0.02,
  },
};

export function estimateLyriaCost({
  model = 'lyria-4',
  generate = 0,
  extend = 0,
  replace_section = 0,
  cover = 0,
  upload = 0,
  lyrics = 0,
} = {}) {
  const rates = LYRIA_RATES_USD[model];
  if (!rates) {
    throw new Error(`Unsupported model "${model}". Use one of: ${Object.keys(LYRIA_RATES_USD).join(', ')}`);
  }
  const counts = { generate, extend, replace_section, cover, upload, lyrics };
  const breakdown = {};
  let total = 0;

  for (const [action, rawCount] of Object.entries(counts)) {
    const count = Number(rawCount) || 0;
    if (!Number.isInteger(count) || count < 0) {
      throw new Error(`Count for "${action}" must be a non-negative integer.`);
    }
    if (count > 0 && rates[action] === undefined) {
      throw new Error(`Action "${action}" is not available on model "${model}" (Lyria 4 exclusive).`);
    }
    const cost = Number(((rates[action] ?? 0) * count).toFixed(4));
    breakdown[action] = cost;
    total += cost;
  }

  return {
    model,
    billing_unit: 'flat_usd_per_call',
    failed_task_refund: '100%',
    counts,
    unit_rates_usd: rates,
    breakdown_usd: breakdown,
    total_usd: Number(total.toFixed(4)),
    pricing_url: 'https://beatapi.io/pricing',
    model_page: 'https://beatapi.io/lyria-api',
  };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const args = process.argv.slice(2);
  const opts = { model: 'lyria-4', generate: 1, extend: 0, replace_section: 0, cover: 0, upload: 0, lyrics: 0 };
  for (let i = 0; i < args.length; i += 2) {
    const flag = args[i]?.replace(/^--/, '');
    const val = args[i + 1];
    if (flag === 'model' && val) opts.model = val;
    else if (flag in opts && val !== undefined) opts[flag] = Number(val);
  }
  console.log(JSON.stringify(estimateLyriaCost(opts), null, 2));
}
