import {key, makeChrome, makeWindow, manifest, read, run, tick} from './context.js';

function makePage(selected) {
  const page = makeWindow('<title>Field notes</title>');
  page.chrome = makeChrome({});
  page.getSelection = () => selected;
  manifest.content_scripts[0].js.forEach(path => run(page, path));
  return page;
}

function connect(page, popup) {
  const tab = {id: 1};
  page.chrome.runtime.sendMessage = async msg =>
    popup.chrome.runtime.onMessage.fire(msg, {tab});
  popup.chrome.tabs = {query: async () => [tab],
    sendMessage: async (_, msg) =>
      page.chrome.runtime.onMessage.fire(msg, {id: 'test'})};
}

function start(popup) {
  const scripts = popup.document.querySelectorAll('script[src]');
  for (const script of scripts) {
    const path = new URL(script.getAttribute('src'), 'https://example.org/popup/');
    run(popup, path.pathname.slice(1));
  }
}

export async function open(selected, fetch, data = {settings: {apiKey: key}}) {
  const popup = makeWindow(read(manifest.action.default_popup));
  popup.fetch = fetch;
  popup.chrome = makeChrome(data);
  connect(makePage(selected), popup);
  start(popup);
  await tick();
  return {popup, data, get: id => popup.document.getElementById(id)};
}

export async function save(status, selected = '') {
  const requests = [];
  const fetch = recordRequests(requests, status);
  const view = await open(selected, fetch);
  view.get('save').click();
  await tick();
  return {...view, requests};
}


function recordRequests(requests, status) {
  return async (url, options) => {
    requests.push({url, options});
    return {status};
  };
}
