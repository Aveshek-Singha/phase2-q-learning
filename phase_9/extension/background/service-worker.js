importScripts('/shared/constants.js', '/shared/storage.js',
  '/shared/api-client.js', '/background/outbox.js');

async function initialize() {
  await protectStorage();
  const existing = await chrome.alarms.get(CONFIG.alarm);
  if (existing) return;
  await chrome.alarms.create(CONFIG.alarm, {periodInMinutes: CONFIG.interval});
}

function startWorker() {
  initialize().then(scheduleFlush)
    .catch(error => console.error('Worker initialization failed', error.name));
}

function handleAlarm(alarm) {
  if (alarm.name === CONFIG.alarm) scheduleFlush();
}

function handleChange(changes, area) {
  if (area === STORAGE.local) handleLocal(changes);
}

function handleLocal(changes) {
  if (changes.settings) scheduleFlush();
}

chrome.runtime.onInstalled.addListener(startWorker);
chrome.runtime.onStartup.addListener(startWorker);
chrome.alarms.onAlarm.addListener(handleAlarm);
chrome.storage.onChanged.addListener(handleChange);
