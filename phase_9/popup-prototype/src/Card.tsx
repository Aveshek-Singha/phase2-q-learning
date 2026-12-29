import {useState} from 'react';
import logo from '../../extension/icons/48.png';
import {Icon} from './Icon';
import {ready, offline, rejected, empty, excerpt, site,
  invalid, saving, recovery, states, title, copyFeedbackMs} from './states';
import type {Entry, Props, State} from './types';

function Copy({text}: {text: string}) {
  const [feedback, set] = useState('');
  const copy = () => copyText(text, set);
  return <button id="copy" disabled={!text} onClick={copy} aria-label="Copy capture"
    title="Copy capture">{feedback || <Icon name="copy"/>}</button>;
}

async function copyText(text: string, set: (message: string) => void) {
  await navigator.clipboard.writeText(text).then(
    () => set('Copied'), error => showCopyError(error, set));
  setTimeout(() => set(''), copyFeedbackMs);
}

function showCopyError(error: unknown, set: (message: string) => void) {
  console.warn('Demo clipboard write failed', error instanceof Error ? error.name : 'Unknown error');
  set('Copy failed');
}

function Preview({state}: {state: State}) {
  const text = empty.has(state) ? '' : excerpt;
  const count = state === invalid ? '5,001 chars' : text.length + ' chars';
  return <article><div className="meta"><small>{text ? 'Selection' : 'Page capture'}</small>
    <span>{text && count}</span><Copy text={text}/></div>
    <blockquote>{text}{state === invalid && ' …'}</blockquote>
    <div className="origin"><Icon name="globe"/><span>{text && site}</span></div></article>;
}

function Settings({state, choose}: Props) {
  const denied = state === rejected;
  return <details key={String(denied)} open={denied}><summary><Icon name="settings"/>Settings</summary>
    <form onSubmit={event => { event.preventDefault(); choose(denied ? saving : ready); }}>
      <label>Local API key · simulated<input value="••••••••••••" disabled/></label>
      <button>Use demo key</button>
    </form></details>;
}

function History({entries}: {entries: Entry[]}) {
  return <details><summary><Icon name="history"/>Recent captures</summary>
    <ol>{entries.map(({time, result}, index) => <li key={index}>
      <strong>{title}</strong>{time} · {result}</li>)}</ol></details>;
}

function Actions({state, choose}: Props) {
  const retry = () => choose(state === offline ? saving : ready);
  return <><button id="save" disabled={state !== ready} onClick={() => choose(saving)}>
    <Icon name="bookmark"/>Save capture</button>
    <p id="status" role="status" className={states.indexOf(state) >= states.indexOf(offline) ? 'warn' : ''}>{state}</p>
    {recovery.has(state) && <button id="retry" onClick={retry}>{recovery.get(state)}</button>}</>;
}

export function Card({entries, ...props}: Props & {entries: Entry[]}) {
  const waiting = [offline, rejected].some(value => value === props.state);
  const list = waiting ? [{time: 'Just now', result: props.state}, ...entries] : entries;
  return <section className="leaf" aria-label="Popup preview">
    <header><img src={logo} width="34" alt=""/>Leafmark
      <small id="pending" className={waiting ? 'busy' : ''}>{Number(waiting)} waiting</small></header>
    <Preview state={props.state}/><Actions {...props}/>
    <History entries={list}/><Settings {...props}/></section>;
}
