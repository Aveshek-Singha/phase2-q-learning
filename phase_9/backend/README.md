# Leafmark setup and API

[Phase 9 overview](../README.md) · [AI assistance](../docs/ai-use.md)

A capture has one UUID from browser to Supabase. The extension uses
plain HTML, CSS and classic JavaScript. [Preview all eight popup states on Vercel](https://leafmark-phase-9.vercel.app/).
The gallery uses sample data and runs independently of the API.

```mermaid
flowchart TD
    Page[HTTPS content script] -->|runtime.sendMessage| Popup
    Popup -->|POST /items + X-API-Key| API[FastAPI on loopback]
    Popup -->|write before sending| Local[chrome.storage.local]
    Local -->|pending captures| Alarm[MV3 alarm worker]
    Alarm -->|retry same ID| API
    API -->|one transaction| DB[(SQLite items and mirror_jobs)]
    DB -->|oldest due job| Worker[Async delivery worker]
    Worker -->|upsert or delete| Remote[(Supabase)]
    Worker -->|result or next attempt| DB
```

## Start the backend

Use Python 3.12 or 3.13 with SQLite 3.35+. From this backend directory,
create a virtual environment. Copy the example only on a fresh installation.
Never overwrite an existing local configuration.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

**Bash**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

1. In Supabase SQL Editor, run [schema.sql](supabase/schema.sql) for a fresh
   project, then run [delete-guard.sql](supabase/delete-guard.sql). On an
   existing project with captured_items, apply only delete-guard.sql before
   starting the updated backend. Use the captured_items table that this
   migration protects. Keep the server credential private.
2. Set `SUPABASE_URL` to the project HTTPS origin without a trailing slash
   and `SUPABASE_SECRET_KEY` to the project's secret key. The HTTP client
   uses the `apikey` header alone. It never follows redirects.
3. Set `API_KEYS` to a fresh, URL-safe local key of at least 32 characters.
   A private way to generate it is to use a password manager or Python's
   `secrets.token_urlsafe(32)`. This is the only credential for the popup.
   Non-secret defaults are in [config.json](config.json). Existing environment
   variables or .env entries may override these defaults. Keep live credentials
   in the ignored .env file alongside this backend README.
4. Run the following command from this directory. Use one process so only
   one worker takes jobs. SQLite initializes automatically under `data/`.

```sh
python -m uvicorn app.main:start --factory --host 127.0.0.1 --port 8000
```

Check [health](http://127.0.0.1:8000/health) and [OpenAPI](http://127.0.0.1:8000/docs).
Invalid configuration prevents startup. Use Ctrl+C to stop.

## Load unpacked in Chrome

1. Use Chrome 130 or later. Extract `phase-9-extension.zip` into a dedicated
   folder or use the sibling `extension/` directory directly.
2. Open `chrome://extensions`, enable Developer mode, choose **Load unpacked**
   and select the directory containing `manifest.json`. Pin Leafmark.
3. Confirm ID `jknbbpdipkfeeekjkkjfdanmdakmdahf`. The manifest contains
   the public key that fixes the ID. Set `EXTENSION_ORIGIN` to the matching
   `chrome-extension://` origin if you change the public key.
4. Reload a normal HTTPS page. Open Leafmark → Settings, enter one local
   key from `API_KEYS`, and choose **Update key**. Never enter a Supabase key.
5. Highlight a short passage and open Leafmark. Review the preview and press
   **Save capture**. Without a selection it captures the title. The API also
   receives the page title, URL and time. Avoid sensitive text and URLs.

The popup requests the active tab's capture on open. The top-frame content
script sends the result via `chrome.runtime.sendMessage` with the request ID.
It can read ordinary selections and supported text fields. Password fields
are skipped. Cross-frame selections, browser pages, restricted stores and
HTTP pages are unsupported. Reload pages opened before installation.

## API examples

These commands use a Bash shell in the backend folder with the virtual
environment active. They read the first local key without echoing it.
Keep tracing off. The temporary header travels to curl on standard input.

```bash
base=http://127.0.0.1:8000
authcurl() {
  python -c 'from app.config.settings import Settings; print("X-API-Key: "+Settings().api_keys.get_secret_value().split(",")[0])' |
    curl -sS -i -H @- "$@"
}
id=$(python -c 'import uuid; print(uuid.uuid4())')
item=$(printf '{"id":"%s","text":"Read later","page_title":"Example","page_url":"https://example.org/","source":"selection","captured_at":"2026-12-19T09:00:00Z"}' "$id")
curl -i "$base/health"
curl -i "$base/items"
authcurl -H 'Content-Type: application/json' -d "$item" "$base/items"
authcurl -H 'Content-Type: application/json' -d "$item" "$base/items"
authcurl "$base/items?limit=20&offset=0"
curl -i -X OPTIONS "$base/items" -H 'Origin: https://example.org' -H 'Access-Control-Request-Method: POST'
# Wait for mirror.status to reach succeeded before checking the remote row.
authcurl -X DELETE "$base/items/$id"
```

| Request | Expected behavior |
|---|---|
| GET /health | 200 after SQLite responds |
| POST /items | 201 after local commit, 200 on replay with first payload, 409 for a deleted UUID |
| GET /items | Newest first, limit 1–100, offset ≥ 0, mirror state per item |
| DELETE /items/{id} | 204 then 404 on repetition |
| Missing or incorrect key on any items route | 401 |
| Invalid input | 422, including blank text, over 5,000 characters, title over 300, extra fields, non-HTTP(S) URL or missing time zone |
| Foreign preflight | No allow-origin header |

## Recovery and delivery guarantees

**Local API down.** Before sending, the popup writes `outbox:<uuid>` to
`chrome.storage.local`. Network failures, 408, 429, 5xx and 401 retain it.
A one-minute alarm, startup or key change wakes the service worker.
Browser locks serialize delivery per UUID. A replay uses the original ID. Other 4xx
responses are terminal. History shows the latest delivery result for each of the last ten submissions,
while the waiting count reflects the current queue. Clearing extension data
or uninstalling removes undelivered captures.

**Supabase down.** An item and its job commit together. The worker wakes on
commit or polls each second. It retries transport errors and HTTP 408, 429,
500, 502–504 and 520–524. After failure number n, the upper delay is
`min(60, 2 × 2^(n−1))` seconds. Randomizing between half and all of that
delay spreads retries out. Retry-After can extend the wait. Connect and
read timeouts are 3 and 5 seconds. Restarting resumes pending jobs from disk.

**Permanent failures.** Other statuses or ten failed attempts mark the job
dead. Inspect the sanitized error, repair configuration and restart. A dead
job needs manual intervention. Reposting the same ID returns existing state.
Find the affected item UUID and job_id in the mirror.dead log. After fixing
the cause, run the following from the backend directory, replacing 17 with
the logged job ID.

```sh
python -m app.retry.requeue 17
```

This resets the attempt counter only for an eligible dead job. The worker
will pick it up on the next poll using the original UUID. Successful,
cancelled and pending jobs are ineligible, as are uploads whose local item
was deleted. Verify mirror.succeeded and the remote row or deletion.

**Why Supabase.** Persistent Postgres storage and conflict handling on our UUID
make a timeout safe to retry even when the remote write already committed.
Deleting an item cancels pending uploads, clears stored job snapshots and
queues a remote delete. Conditional updates ignore late acknowledgments.
Deletion preserves the job ID history to reject stale client replays.
Supabase stores a deletion marker containing only the capture ID. The
delete RPC writes the marker and removes the remote row in one transaction.
A database trigger serializes upserts against the marker, so an upsert
that arrives after deletion cannot recreate the capture. Keep the markers
for as long as old requests may be replayed.

Run the [SQL regression](supabase/delete-guard-regression.sql) on a disposable
database after applying the schema and migration. The script rolls back its
fixtures.

## Security and rotation

- Bind to loopback. CORS allows only the configured extension origin.
  The manifest requests storage and alarms with HTTPS content access.
  It has no host permission for the HTTP API. Clients outside browsers can
  send arbitrary origins, so the API compares every candidate key with
  `compare_digest`. Read access also requires a key.
- The server logs key slot numbers and job metadata. Keep secrets in
  ignored `.env` files. Protect the SQLite directory and Chrome profile.
  The worker restricts local storage to trusted contexts at install and
  startup. Chrome profile storage is unencrypted. The popup uses textContent.
- To rotate, temporarily set `API_KEYS=old,new` with actual URL-safe values
  and no spaces. Restart, update installed popups, verify traffic has moved
  to slot 2 and waiting counts clear. Remove slot 1 and restart. For a
  compromised key, revoke it immediately. Rotate Supabase credentials
  independently in the dashboard and backend, then verify a fresh capture.

## Verification

Install `requirements-dev.txt` and run `python -m pytest`, `mypy app tests`,
`ruff check app tests` and `ruff format --check app tests`. Tests use temporary
SQLite files and substitute remote clients. The extension harness runs with
`npm ci` and `npm test` from the sibling gallery directory.

Manual checks in Chrome include selecting text, saving a title, opening a
pre-install tab, using an incorrect local key, rotating the key, and stopping
the backend during a save. Restart it and verify the outbox drains and only
one matching UUID exists. To exercise mirror recovery, leave the API running
and disconnect Internet access briefly. Save from an already loaded page,
inspect the pending job, then reconnect before the retry limit.

[Annotated recovery evidence](../docs/failure-test-log.md) ·
[Verification log](../docs/verification-log.md)
