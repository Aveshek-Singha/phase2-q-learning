import {createRoot} from 'react-dom/client';
import {useEffect, useRef, useState} from 'react';
import '../../extension/popup/popup.css';
import logo from '../../extension/icons/48.png';
import './gallery.css';
import {Card} from './Card';
import {Icon} from './Icon';
import {states, labels, ready, saving, saved, delay, historyLimit} from './states';
import type {Entry, Props, State} from './types';

function Help() {
  const ref = useRef<HTMLDialogElement>(null);
  return <><button onClick={() => ref.current?.showModal()}><Icon name="help"/>How it works</button>
    <dialog ref={ref} aria-label="How it works"><button aria-label="Close" onClick={() => ref.current?.close()}><Icon name="close"/></button>
      <HelpContent/>
    </dialog></>;
}

function HelpContent() {
  return <><h2>How it works</h2>
      <p>In Chrome, select text on an HTTPS page and open Leafmark. With nothing selected, Leafmark uses the page title.</p>
      <p>Choose <b>Save capture</b> to send it to your local server. If the server is offline, Leafmark keeps a copy and retries automatically.</p>
      <p>Try <b>Offline</b> and then <b>Retry now</b> here. This demo simulates a restored connection. Sample history clears on reset or refresh.</p>
    </>;
}

function Picker({state, choose}: Props) {
  const index = states.indexOf(state);
  const shift = (n: number) => choose(states[(index + n + states.length) % states.length]);
  return <div className="picker"><label><select aria-label="Preview state" value={state}
    onChange={e => choose(states[e.target.selectedIndex])}>
    {states.map((s, i) => <option key={s} value={s}>{labels[i]}</option>)}</select><Icon name="down"/></label>
    <button aria-label="Previous state" onClick={() => shift(-1)}><Icon name="left"/></button>
    <button aria-label="Next state" onClick={() => shift(1)}><Icon name="right"/></button></div>;
}

function Intro(props: Props) {
  return <section className="intro"><div className="tag">Interactive demo</div>
    <h1>Keep what<br/><em>moves you.</em></h1>
    <p>Save highlights and page titles in one click.<br/>Leafmark keeps them safe, even offline.</p>
    <div className="caption">Preview state <span>{states.indexOf(props.state) + 1} / {states.length}</span></div>
    <Picker {...props}/></section>;
}

function useDemo(state: State, choose: Props['choose']) {
  const [entries, update] = useState<Entry[]>([]);
  useEffect(() => advanceDemo(state, choose), [state, choose]);
  useEffect(() => rememberDemo(state, update), [state, update]);
  return entries;
}

function advanceDemo(state: State, choose: Props['choose']) {
  if (state === saving) return scheduleSave(choose);
}

function scheduleSave(choose: Props['choose']) {
  const timer = setTimeout(() => choose(saved), delay);
  return () => clearTimeout(timer);
}

function rememberDemo(state: State, update: (apply: (list: Entry[]) => Entry[]) => void) {
  if (state === saved) {
    const time = new Date().toLocaleTimeString();
    update(list => [{time, result: saved}, ...list].slice(0, historyLimit));
  }
}

function Demo() {
  const [state, choose] = useState<State>(ready);
  const entries = useDemo(state, choose);
  return <main><Intro {...{state, choose}}/><Card {...{state, choose, entries}}/></main>;
}

function Gallery() {
  const [version, reset] = useState(0);
  return <><nav><div><img src={logo} width="40" alt=""/>Leafmark</div>
    <Help/><button title="Reset demo" aria-label="Reset demo" onClick={() => reset(version + 1)}>
      <Icon name="history"/></button></nav><Demo key={version}/>
    <footer>Sample data only · No account required</footer></>;
}

createRoot(document.getElementById('root')!).render(<Gallery/>);
