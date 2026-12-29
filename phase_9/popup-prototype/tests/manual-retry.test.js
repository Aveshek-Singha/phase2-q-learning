import test from 'node:test';
import assert from 'node:assert/strict';
import {tick} from './context.js';
import {save} from './popup.js';

const queued = data => Object.keys(data).filter(k => k.startsWith('outbox:'));

test('manual retry delivers the same capture and updates the visible status', async () => {
  const {get, data, popup} = await save(503, 'A 🌲');
  assert.equal(get('count').textContent, '3 chars');
  assert.equal(get('retry').hidden, false);
  await assertManualReplay({get, data, popup});
  assert.equal(get('status').textContent, 'Saved, mirror queued');
  assert.equal(get('pending').textContent, '0 waiting');
  assert.equal(get('retry').hidden, true);
});

async function assertManualReplay({get, data, popup}) {
  const [queuedKey] = queued(data);
  const sent = [];
  popup.fetch = async (_, options) => recordCapture(sent, options);
  get('retry').click();
  await tick();
  assert.deepEqual(sent, [queuedKey.slice('outbox:'.length)]);
}

function recordCapture(sent, options) {
  sent.push(JSON.parse(options.body).id);
  return {status: 201};
}

test('failed retry resets the button and preserves the capture', async () => {
  const {get, data, popup} = await save(503);
  popup.console.error = () => undefined;
  popup.navigator.locks.request = rejectRetry;
  await get('retry').onclick();
  assert.equal(get('retry').disabled, false);
  assert.equal(get('retry').textContent, 'Retry now');
  assert.equal(queued(data).length, 1);
});

async function rejectRetry() {
  throw new Error('Queue unavailable');
}
