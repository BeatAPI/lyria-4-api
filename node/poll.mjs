/**
 * Zero-dependency polling helper for BeatAPI GET /v1/tasks/{task_id}.
 */
export async function pollTask(
  taskId,
  {
    apiKey = (process.env.BEATAPI_API_KEY || '').trim(),
    baseUrl = (process.env.BEATAPI_BASE_URL || 'https://api.beatapi.io').replace(/\/+$/, ''),
    timeoutSeconds = 600,
  } = {},
) {
  if (!apiKey) {
    throw new Error('Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys');
  }
  const deadline = Date.now() + timeoutSeconds * 1000;
  const encodedId = encodeURIComponent(String(taskId).trim());

  while (true) {
    const res = await fetch(`${baseUrl}/v1/tasks/${encodedId}`, {
      headers: { Authorization: `Bearer ${apiKey}` },
    });
    const body = await res.json();
    if (!res.ok) {
      throw new Error(body?.error?.message || `BeatAPI HTTP ${res.status}`);
    }
    const task = body.data;
    if (['succeeded', 'failed', 'canceled'].includes(task.status)) {
      return task;
    }
    if (Date.now() >= deadline) {
      throw new Error(`Task ${taskId} still ${task.status} after ${timeoutSeconds}s`);
    }
    const waitSec = Math.max(3, Math.min(15, Number(task.poll_after_seconds) || 5));
    await new Promise((resolve) => setTimeout(resolve, waitSec * 1000));
  }
}

if (import.meta.url === `file://${process.argv[1]}` && process.argv[2]) {
  const result = await pollTask(process.argv[2]);
  console.log(JSON.stringify(result, null, 2));
}
