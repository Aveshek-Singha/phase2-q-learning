function classify(response) {
  if (response.status === HTTP.unauthorized) return STATE.rejected;
  if (response.status === HTTP.ok) return STATE.replay;
  if (response.status === HTTP.created) return STATE.saved;
  if (response.status >= HTTP.serverError) return STATE.offline;
  if (HTTP.temporary.includes(response.status)) return STATE.offline;
  return STATE.invalid;
}

function send(item, key) {
  return fetch(CONFIG.api, {
    method: 'POST', redirect: 'error', credentials: 'omit',
    headers: {'Content-Type': 'application/json', [HTTP.key]: key},
    body: JSON.stringify(item), signal: AbortSignal.timeout(CONFIG.timeout)
  });
}

async function postItem(item, key) {
  try {
    return classify(await send(item, key));
  } catch (error) {
    console.warn('API unavailable', error.name);
    return STATE.offline;
  }
}

async function deliver(item, key) {
  const result = await postItem(item, key);
  if ([STATE.offline, STATE.rejected].includes(result)) return result;
  await store.remove(queueKey(item));
  return result;
}
