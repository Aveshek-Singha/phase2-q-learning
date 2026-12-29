function getFieldText(field) {
  if (field instanceof HTMLTextAreaElement) return readRange(field);
  if (field instanceof HTMLInputElement) return readInput(field);
  return '';
}

function readInput(field) {
  if (field.type === 'password') return '';
  return readRange(field);
}

function readRange(field) {
  return field.value.slice(field.selectionStart, field.selectionEnd);
}

function getSelectionText() {
  const field = document.activeElement;
  if (field?.type === 'password') return '';
  const selected = window.getSelection()?.toString().trim();
  if (selected) return selected;
  return getFieldText(field).trim();
}

function getCapture(requestId) {
  const selected = getSelectionText();
  const source = selected ? CONFIG.selection : CONFIG.title;
  const text = selected ? selected : document.title.trim();
  return {type: CONFIG.result, requestId, source, text,
    pageTitle: document.title, pageUrl: location.href,
    capturedAt: new Date().toISOString()};
}

function handleRequest(message, sender) {
  if (sender.id === chrome.runtime.id) handleCapture(message);
}

function handleCapture(message) {
  if (message?.type === CONFIG.request) sendCapture(message.requestId);
}

function sendCapture(requestId) {
  chrome.runtime.sendMessage(getCapture(requestId))
    .catch(() => console.warn('Capture recipient closed'));
}

chrome.runtime.onMessage.addListener(handleRequest);
