import test from 'node:test';
import assert from 'node:assert/strict';
import {bootWorker, key, manifest, tick} from './context.js';
import {open, save} from './popup.js';

const queued = data => Object.keys(data).filter(k => k.startsWith('outbox:'));

test('MV3 least privilege', () => {
  assert.equal(manifest.manifest_version, 3);
  assert.deepEqual(manifest.permissions, ['storage', 'alarms']);
  assert.equal(manifest.host_permissions, undefined);
  assert.deepEqual(manifest.content_scripts[0].matches, ['https://*/*']);
});

test('display selection as literal text', async () => {
  const text = '<img src=x onerror=alert(1)>';
  const {get, requests} = await save(201, text);
  assert.equal(get('preview').textContent, text);
  assert.equal(get('preview').childElementCount, 0);
  assert.equal(JSON.parse(requests[0].options.body).source, 'selection');
  assert.equal(get('status').textContent, 'Saved, mirror queued');
});

test('title fallback with local key and history', async () => {
  const {requests, data} = await save(201);
  assert.equal(requests[0].options.headers['X-API-Key'], key);
  assert.equal(requests[0].url, 'http://127.0.0.1:8000/items');
  assert.equal(JSON.parse(requests[0].options.body).source, 'page_title');
  assert.equal(data.history[0].title, 'Field notes');
  assert.equal(queued(data).length, 0);
});

test('missing key and length limit', async () => {
  const missing = await open('Example', undefined, {});
  assert.equal(missing.get('settings').open, true);
  const long = await save(201, 'a'.repeat(5001));
  assert.equal(long.requests.length, 0);
});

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
  const next = bootWorker(data, async (_, options) => {
    calls.push(options.body);
    return {status: 201};
  });
  next.chrome.alarms.onAlarm.fire({name: data.alarm});
  await tick();
  assert.deepEqual(calls, [expected]);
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
  const worker = bootWorker(data, async () => {
    data.settings = {apiKey: crypto.randomUUID()};
    return {status: 401};
  });
  worker.chrome.runtime.onStartup.fire();
  await tick();
  assert.equal(data.needsKey, undefined);
});

test('valid replay clears stale rejection', async () => {
  const {data} = await save(401);
  const worker = bootWorker({...data, needsKey: true}, async () => ({status: 201}));
  worker.chrome.runtime.onStartup.fire();
  await tick();
  const state = await worker.chrome.storage.local.get('needsKey');
  assert.equal(state.needsKey, false);
});

test('manual retry delivers the same capture and updates the visible status', async () => {
  const {get, data, popup} = await save(503, 'A 🌲');
  assert.equal(get('count').textContent, '3 chars');
  assert.equal(get('retry').hidden, false);
  const [queuedKey] = queued(data);
  const sent = [];
  popup.fetch = async (_, options) => {
    sent.push(JSON.parse(options.body).id);
    return {status: 201};
  };
  get('retry').click();
  await tick();
  assert.deepEqual(sent, [queuedKey.slice('outbox:'.length)]);
  assert.equal(get('status').textContent, 'Saved, mirror queued');
  assert.equal(get('pending').textContent, '0 waiting');
  assert.equal(get('retry').hidden, true);
});
