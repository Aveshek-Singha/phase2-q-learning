import test from 'node:test';
import assert from 'node:assert/strict';
import {key, manifest} from './context.js';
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
