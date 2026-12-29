async function retryWaiting() {
  const button = element('retry');
  button.disabled = true;
  button.textContent = 'Retrying…';
  await navigator.locks.request(CONFIG.alarm, flush);
  await refresh();
  button.textContent = 'Retry now';
  button.disabled = false;
}

async function copyPreview() {
  const button = element('copy');
  const icon = button.querySelector('svg');
  button.disabled = true;
  const result = await writePreview().catch(copyFailure);
  button.textContent = result;
  setTimeout(() => restoreCopy(icon), 1600);
}

async function writePreview() {
  try {
    await navigator.clipboard.writeText(element('preview').textContent);
    return 'Copied';
  } catch (error) {
    console.warn('Clipboard write failed', error.name);
    throw new CopyPreviewError('Copy failed', {cause: error});
  }
}

class CopyPreviewError extends Error {}

function copyFailure(error) {
  if (error instanceof CopyPreviewError) return error.message;
  console.error('Unexpected copy failure', error.name);
  return 'Copy failed';
}

function restoreCopy(icon) {
  element('copy').replaceChildren(icon);
  element('copy').disabled = false;
}

element('copy').onclick = copyPreview;
element('retry').onclick = () => retryWaiting().catch(showFailure);
