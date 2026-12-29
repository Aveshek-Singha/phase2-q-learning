const requestId = crypto.randomUUID();
const active = chrome.tabs.query({active: true, currentWindow: true})
  .then(([tab]) => tab?.id);

function makeItem(message) {
  return {id: crypto.randomUUID(), text: message.text,
    page_title: Array.from(message.pageTitle).slice(0, CONFIG.titleMax).join(''),
    page_url: message.pageUrl, source: message.source,
    captured_at: message.capturedAt};
}

async function persist(item) {
  const key = await readKey();
  if (key.length === 0) return STATE.missing;
  await store.set({[queueKey(item)]: item});
  const result = await deliver(item, key);
  await editHistory(() => remember(item, result));
  return result;
}

async function save(item) {
  showStatus(STATE.saving);
  const result = await navigator.locks.request(queueKey(item), () => persist(item));
  showStatus(result);
  await refresh();
}

async function prepare(item) {
  if (item.text.length === 0) return showStatus(STATE.invalid);
  if (Array.from(item.text).length > CONFIG.textMax) return showStatus(STATE.invalid);
  const {needsKey} = await store.get(STORAGE.needsKey);
  if (needsKey) return showStatus(STATE.rejected);
  showStatus(await readKey() ? STATE.ready : STATE.missing);
}

async function receive(message, sender) {
  if (sender.tab?.id === await active) await accept(message);
}

async function accept(message) {
  chrome.runtime.onMessage.removeListener(listen);
  const item = makeItem(message);
  showPreview(item);
  element('save').onclick = () => save(item).catch(showFailure);
  await prepare(item);
}

function listen(message, sender) {
  if (message?.type === CONFIG.result) verify(message, sender);
}

function verify(message, sender) {
  if (message.requestId === requestId) receive(message, sender).catch(showFailure);
}

async function capture() {
  chrome.runtime.onMessage.addListener(listen);
  const tab = await active;
  if (tab === undefined) return showStatus(STATE.reload);
  await chrome.tabs.sendMessage(tab, {type: CONFIG.request, requestId});
  setTimeout(checkCapture, CONFIG.timeout);
}

function checkCapture() {
  if (chrome.runtime.onMessage.hasListener(listen)) showStatus(STATE.reload);
}

async function configure() {
  const key = element('key').value.trim();
  await navigator.locks.request(CONFIG.keyLock, () => writeKey(key));
  element('key').value = '';
  showStatus(STATE.configured);
}

element('credentials').onsubmit = event => {
  event.preventDefault();
  configure().then(() => location.reload()).catch(showFailure);
};

chrome.storage.onChanged.addListener(showHistory);
showHistory();
capture().catch(error => {
  console.warn('No capture receiver', error.name);
  showStatus(STATE.reload);
});
