import test from 'node:test';
import assert from 'node:assert/strict';
import {bootWorker, tick} from './context.js';
import {save} from './popup.js';

const queued = data => Object.keys(data).filter(k => k.startsWith('outbox:'));

test('rejected credential retains item until rotation', async () => {
  const {data, get} = await save(401);
  assert.equal(queued(data).length, 1);
  assert.equal(get('settings').open, true);
  const worker = bootWorker(data, async () => ({status: 200}));
  worker.chrome.storage.onChanged.fire({settings: {}}, 'local');
  await tick();
  assert.equal(queued(data).length, 0);
});

test('offline, cold start, alarm replay', async () => {
  const {data, requests} = await save(503);
  const worker = bootWorker(data, async () => {throw new TypeError();});
  worker.chrome.runtime.onStartup.fire();
  await tick();
  assert.equal(data.access, 'TRUSTED_CONTEXTS');
  assert.equal(queued(data)[0], 'outbox:' + JSON.parse(requests[0].options.body).id);
  await recover(data, requests[0].options.body);
});

async function recover(data, expected) {
  const calls = [];
  const next = bootWorker(data, recordDelivery(calls));
  next.chrome.alarms.onAlarm.fire({name: data.alarm});
  await tick();
  assert.deepEqual(calls, [expected]);
  assertRecovered(data);
}

function recordDelivery(calls) {
  return async (_, options) => {
    calls.push(options.body);
    return {status: 201};
  };
}

function assertRecovered(data) {
  assert.equal(data.history[0].result, 'Saved, mirror queued');
  assert.equal(queued(data).length, 0);
}

test('permanent validation errors do not loop', async () => {
  const {data, get} = await save(422);
  assert.equal(queued(data).length, 0);
  assert.match(get('status').textContent, /Invalid/);
});

test('old rejection cannot invalidate replacement key', async () => {
  const {data} = await save(503);
  const worker = bootWorker(data, rotateOnRejection(data));
  worker.chrome.runtime.onStartup.fire();
  await tick();
  assert.equal(data.needsKey, undefined);
});

function rotateOnRejection(data) {
  return async () => {
    data.settings = {apiKey: crypto.randomUUID()};
    return {status: 401};
  };
}

test('valid replay clears stale rejection', async () => {
  const {data} = await save(401);
  const worker = bootWorker({...data, needsKey: true}, async () => ({status: 201}));
  worker.chrome.runtime.onStartup.fire();
  await tick();
  const state = await worker.chrome.storage.local.get('needsKey');
  assert.equal(state.needsKey, false);
});
