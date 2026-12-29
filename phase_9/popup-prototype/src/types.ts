import type {states} from './states';
export type State = typeof states[number];
export type Props = Readonly<{state: State; choose: (next: State) => void}>;
export type Entry = {time: string; result: string};
