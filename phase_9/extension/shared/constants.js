const CONFIG = Object.freeze({
  api: 'http://127.0.0.1:8000/items',
  request: 'CAPTURE_REQUEST',
  result: 'CAPTURE_RESULT',
  selection: 'selection',
  title: 'page_title',
  prefix: 'outbox:',
  alarm: 'leafmark-flush',
  interval: 1,
  keyLock: 'leafmark-key',
  historyLock: 'leafmark-history',
  invalidKey: 'InvalidKey',
  keyPattern: /^[A-Za-z0-9_-]{32,}$/,
  timeout: 6000,
  historySize: 10,
  copyFeedbackMs: 1600,
  textMax: 5000,
  titleMax: 300,
  accessLevel: 'TRUSTED_CONTEXTS'
});

const STORAGE = Object.freeze({
  settings: 'settings', history: 'history', needsKey: 'needsKey', local: 'local'
});

const HTTP = Object.freeze({
  ok: 200, created: 201, unauthorized: 401, serverError: 500,
  temporary: Object.freeze([408, 429]), key: 'X-API-Key'
});

const STATE = Object.freeze({
  capture: 'Capturing…',
  ready: 'Ready to save',
  saving: 'Saving…',
  saved: 'Saved, mirror queued',
  replay: 'Already saved',
  offline: 'Backend unreachable, kept in outbox',
  rejected: 'API key rejected. Update it in settings.',
  missing: 'Enter your local API key in settings.',
  invalid: 'Invalid capture. Select up to 5,000 characters.',
  reload: 'Reload this tab or open an HTTPS page.',
  failure: 'Storage unavailable. Check extension settings.',
  configured: 'Key stored. Waiting items will retry automatically.'
});
