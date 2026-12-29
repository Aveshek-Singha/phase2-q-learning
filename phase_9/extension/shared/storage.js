const store = chrome.storage.local;

function protectStorage() {
  return store.setAccessLevel({accessLevel: CONFIG.accessLevel});
}

async function readKey() {
  const {settings} = await store.get(STORAGE.settings);
  return settings?.apiKey ?? '';
}

async function writeKey(apiKey) {
  if (CONFIG.keyPattern.test(apiKey) === false) throw new Error(CONFIG.invalidKey);
  await protectStorage();
  await store.set({settings: {apiKey}, needsKey: false});
}

function queueKey(item) {
  return CONFIG.prefix + item.id;
}

async function waitingKeys() {
  const keys = await store.getKeys();
  return keys.filter(key => key.startsWith(CONFIG.prefix));
}

function editHistory(action) {
  return navigator.locks.request(CONFIG.historyLock, action);
}

async function updateResult(id, result) {
  const {history = []} = await store.get(STORAGE.history);
  const updated = history.map(row => row.id === id ? {...row, result} : row);
  await store.set({history: updated});
}

async function remember(item, result) {
  const {history = []} = await store.get(STORAGE.history);
  const recent = history.filter(row => row.id !== item.id);
  const row = {id: item.id, title: item.page_title,
    time: item.captured_at, result};
  await store.set({history: [row, ...recent].slice(0, CONFIG.historySize)});
}
