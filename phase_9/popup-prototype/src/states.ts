export const states = [
  'Capturing…', 'Ready to save', 'Saving…', 'Saved, mirror queued',
  'Backend unreachable, kept in outbox', 'API key rejected. Update it in settings.',
  'Invalid capture. Select up to 5,000 characters.',
  'Reload this tab or open an HTTPS page.'
] as const;
export const labels = ['Capturing', 'Ready to save', 'Saving', 'Saved',
  'Offline', 'Key rejected', 'Invalid selection', 'Reload required'];
export const [capture, ready, saving, saved, offline, rejected, invalid, reload] = states;
export const excerpt = 'On a clear day, the mountains look close enough to touch.';
export const title = 'Field notes from the mountains';
export const site = 'example.org';
export const delay = 1050;
export const copyFeedbackMs = 1600;
export const historyLimit = 10;
export const empty = new Set<string>([capture, reload]);
export const recovery = new Map<string, string>([
  [offline, 'Retry now'], [invalid, 'Try shorter selection'], [reload, 'Reload sample'],
  [saved, 'Try another capture']
]);
