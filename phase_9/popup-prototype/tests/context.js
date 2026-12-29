import {Script} from 'node:vm';
import {JSDOM} from 'jsdom';
import {readFileSync} from 'node:fs';
import {randomUUID} from 'node:crypto';

export const key = randomUUID();
export const root = new URL('../../extension/', import.meta.url);
export const read = path => readFileSync(new URL(path, root), 'utf8');
export const manifest = JSON.parse(read('manifest.json'));
export const run = (context, path) => new Script(read(path)).runInContext(context.vmContext);
export const tick = () => new Promise(resolve => setTimeout(resolve, 15));

export function makeWindow(html = '') {
  const options = {runScripts: 'outside-only', url: 'https://example.org/'};
  const dom = new JSDOM(html, options);
  const {window} = dom;
  window.vmContext = dom.getInternalVMContext();
  window.navigator.locks = {request: (_, action) => action()};
  window.console.warn = () => undefined;
  return window;
}

export function makeEvent() {
  const callbacks = new Set();
  return {addListener: fn => callbacks.add(fn),
    hasListener: fn => callbacks.has(fn),
    removeListener: fn => callbacks.delete(fn),
    fire: (...args) => [...callbacks].forEach(fn => fn(...args))};
}

export function makeStore(data) {
  return {get: async name => ({[name]: data[name]}),
    set: async values => Object.assign(data, values),
    remove: async name => delete data[name],
    getKeys: async () => Object.keys(data),
    setAccessLevel: async options => {data.access = options.accessLevel;}};
}

export function makeChrome(data) {
  return {runtime: {onMessage: makeEvent(), onStartup: makeEvent(),
    onInstalled: makeEvent(), id: 'test'},
    storage: {local: makeStore(data), onChanged: makeEvent()},
    alarms: {get: async () => undefined, onAlarm: makeEvent(),
      create: async name => {data.alarm = name;}}};
}

export function bootWorker(data, fetch) {
  const worker = makeWindow();
  worker.chrome = makeChrome(data);
  worker.fetch = fetch;
  worker.importScripts = (...paths) => paths.forEach(p => run(worker, p.slice(1)));
  run(worker, manifest.background.service_worker);
  return worker;
}
