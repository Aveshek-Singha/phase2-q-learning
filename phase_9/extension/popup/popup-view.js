const element = id => document.getElementById(id);

function showStatus(message) {
  element('status').textContent = message;
  element('status').classList.toggle('warn', [STATE.invalid, STATE.offline,
    STATE.rejected, STATE.missing, STATE.reload, STATE.failure].includes(message));
  element('save').disabled = message !== STATE.ready;
  if ([STATE.rejected, STATE.missing].includes(message)) {
    element('settings').open = true;
  }
}

function showFailure(error) {
  console.error('Popup failure', error.name);
  showStatus(error.message === CONFIG.invalidKey ? STATE.rejected : STATE.failure);
}

function showPreview(item) {
  element('preview').dataset.captureId = item.id;
  element('copy').disabled = !item.text;
  element('count').textContent = Array.from(item.text).length + ' chars';
  element('preview').textContent = item.text;
  element('site').textContent = new URL(item.page_url).hostname;
  element('source').textContent =
    item.source === CONFIG.title ? 'Page title' : 'Selection';
}

function historyRow(row) {
  const entry = document.createElement('li');
  const time = new Date(row.time).toLocaleString();
  const name = document.createElement('strong');
  name.textContent = row.title;
  entry.append(name, time + ' · ' + row.result);
  return entry;
}

function syncPreview(history, needsKey) {
  const currentId = element('preview').dataset.captureId;
  const current = history.find(row => row.id === currentId);
  if (current) showStatus(current.result);
  if (needsKey) showStatus(STATE.rejected);
}

async function refresh() {
  const keys = await waitingKeys();
  const {history = []} = await store.get(STORAGE.history);
  const {needsKey} = await store.get(STORAGE.needsKey);
  syncPreview(history, needsKey);
  showQueue(keys.length);
  element('history').replaceChildren(...history.map(historyRow));
}

function showQueue(count) {
  const blocked = [STATE.rejected, STATE.missing, STATE.saving];
  element('retry').hidden = count === 0 || blocked.includes(element('status').textContent);
  element('pending').classList.toggle('busy', count > 0);
  element('pending').textContent = count + ' waiting';
}

function showHistory() {
  refresh().catch(showFailure);
}
