async function flushEntry(name) {
  const key = await readKey();
  if (key.length === 0) return;
  await retryItem(name, key);
}

async function retryItem(name, key) {
  const {[name]: item} = await store.get(name);
  if (item === undefined) return;
  const result = await deliver(item, key);
  await editHistory(() => updateResult(item.id, result));

  const sync = () => synchronizeKey(key, result);
  await navigator.locks.request(CONFIG.keyLock, sync);
}

async function synchronizeKey(key, result) {
  if (result === STATE.invalid) console.warn('Rejected capture');
  if (result === STATE.offline) return;
  const isCurrent = key === await readKey();
  if (isCurrent) await store.set({needsKey: result === STATE.rejected});
}

async function flush() {
  for (const name of await waitingKeys()) {
    await navigator.locks.request(name, () => flushEntry(name));
  }
}

function scheduleFlush() {
  navigator.locks.request(CONFIG.alarm, flush)
    .catch(error => console.error('Outbox failed', error.name));
}
