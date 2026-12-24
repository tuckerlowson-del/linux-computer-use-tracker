const STATUS_URL = './status.json';
const POLL_MS = 15 * 60 * 1000;
const $ = (id) => document.getElementById(id);

function formatDate(value) {
  if (!value) return 'Not checked yet';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return 'Not checked yet';
  return new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' }).format(date);
}

function render(data) {
  const announced = data?.announcement_found === true;
  $('statusTitle').textContent = announced ? 'Announcement detected' : 'Not announced yet';
  $('statusSub').textContent = announced
    ? 'A possible Linux Computer Use announcement was detected. Verify the source and rollout details.'
    : 'No affirmative Linux desktop Computer Use announcement was found in the sources checked.';
  $('statusIcon').textContent = announced ? '✓' : '⌛';
  $('estimateDate').textContent = announced
    ? (data.release_date || 'Announcement found')
    : 'Jan – Jun 2027';
  $('estimateCopy').textContent = announced
    ? (data.release_date
        ? 'Official release date detected in an OpenAI announcement. Open the source to verify rollout and availability details.'
        : 'OpenAI wording matching Linux Computer Use was detected, but no exact release date was found in the announcement text.')
    : 'My cautious estimate for a possible Linux desktop-app rollout. OpenAI has not published a release date, so treat this as a guess—not a promise.';
  $('statusDot').style.background = announced ? '#80f0c0' : '#f2bd69';
  $('statusDot').style.boxShadow = announced ? '0 0 12px #80f0c0' : '0 0 12px #f2bd69';
  $('checkedAt').textContent = `Last checked: ${formatDate(data?.last_checked)}`;
  $('updatedStamp').textContent = `STATUS DATA: ${formatDate(data?.last_checked).toUpperCase()}`;
  const box = $('announcement');
  box.replaceChildren();
  if (announced) {
    box.append(document.createTextNode(`Possible official announcement: “${String(data.excerpt || 'A matching announcement was detected.').slice(0, 420)}” `));
    const link = document.createElement('a');
    link.href = data.source_url || 'https://help.openai.com/en/articles/6825453-chatgpt-release-notes';
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.textContent = 'Open source ↗';
    box.appendChild(link);
    box.classList.remove('hidden');
  } else {
    box.classList.add('hidden');
  }
  if (data?.error) {
    $('monitorNote').textContent = `The latest scheduled scan reported an issue: ${data.error}. The tracker will retry on its next scheduled run.`;
  }
}

async function loadStatus(showMessage = false) {
  const button = $('refreshBtn');
  button.disabled = true;
  try {
    const response = await fetch(`${STATUS_URL}?t=${Date.now()}`, { cache: 'no-store' });
    if (!response.ok) throw new Error(`Status file returned HTTP ${response.status}`);
    render(await response.json());
    if (showMessage) $('monitorNote').textContent = 'Loaded the latest published scan. The official-source scan runs every 6 hours.';
  } catch (error) {
    $('monitorNote').textContent = `Could not load status: ${error.message}. Check your connection or try again later.`;
  } finally {
    button.disabled = false;
  }
}

$('refreshBtn').addEventListener('click', () => loadStatus(true));
loadStatus();
setInterval(() => loadStatus(), POLL_MS);
