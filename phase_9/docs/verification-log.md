# Verification log (Phase 9 spike)

Run on 2026-12-18 on Windows 10, Chrome 159 (user agent `Chrome/159.0.0.0`), Python 3.13.17, FastAPI 0.168.3, Starlette 1.10.0, uvicorn 0.58.0.

Setup: a throwaway extension (`phase-9-spike/extension`, outside this folder) was loaded into a separate, temporary Chrome profile. A probe server ran on `127.0.0.1:8000` and logged every request together with its `Origin` header. It had two route groups: `/right/*` allowed the pinned extension origin through CORS, and `/wrong/*` allowed only a fake origin. Every probe POST carried `Content-Type: application/json` and `X-API-Key`, so a CORS check needs a preflight, as it will in the real extension.

| # | Claim being checked | How | Result | Effect on the design |
|---|---|---|---|---|
| V3 | The manifest `key` pins the extension id | Generated an RSA key pair, computed the id from the public key (SHA-256, first 32 hex digits mapped to a–p), then loaded the extension | Chrome reported `jknbbpdipkfeeekjkkjfdanmdakmdahf`, the id computed from the key | **Confirmed.** `EXTENSION_ORIGIN=chrome-extension://jknbbpdipkfeeekjkkjfdanmdakmdahf` |
| — | Loading an unpacked extension from the command line | `chrome.exe --load-extension=…` (also with `--disable-features=DisableLoadExtensionCommandLineSwitch`) | **Ignored** by Chrome 159. Loading works through the DevTools protocol (`--remote-debugging-pipe --enable-unsafe-extension-debugging`, then `Extensions.loadUnpacked`), or by hand with Load unpacked | Graders use Load unpacked. The README must not suggest `--load-extension` |
| **New** | Content-script `matches` patterns also count as host access | Run 1: content script on `http://*/*`, optional host permission **not** granted. The service worker POSTed JSON to `127.0.0.1:8000` | The POST arrived with **no CORS preflight**. Run 2, with the content script narrowed to `https://*/*` and `http://localhost/*`: the preflight came back. `chrome.permissions.getAll().origins` lists the content-script patterns | **Changed the design (plan D6, revised).** The content script now matches `https://*/*` only, with no `host_permissions`, so the extension's calls to `http://127.0.0.1:8000` go through real CORS checks |
| V1 (no permission) | Chrome's Local Network Access restriction blocks the extension's requests to `127.0.0.1` when it has no host access | Run 2: popup and service worker probes with `hostPermission=false` | **Not blocked.** `GET /right/health` → 200, a preflight then `POST /right/probe` → 200, and no local-network prompt | A host permission is *not* needed just to reach localhost on Chrome 159 |
| V2 (no permission) | Without host access, Chrome enforces CORS on the extension's requests | Run 2: `POST /wrong/probe` (preflight answered with no matching origin) | `TypeError: Failed to fetch`. The server saw only the `OPTIONS` request, never the POST | **Confirmed.** Without host access, the server's CORS allowlist does protect the API from other extensions |
| V5 | `tabs.sendMessage` to a tab opened before the extension was installed | Run 2: the test page had loaded before the extension did; the popup was opened on it twice | `Error: Could not establish connection. Receiving end does not exist.` | **Confirmed.** The popup needs a "Reload this tab" state for this exact message |
| V6 | The service worker stops when idle, and an alarm wakes it | A random `bootId` set when the worker script starts; a 1-minute alarm; DevTools closed | Alarms at 00:55, 00:56 and 00:57 UTC each ran in a **new** worker (`0949e4fb`, `a503a5cc`, `e1a02c0a`). During the popup and lab clicks one worker (`497ca259`, started 00:57:57) stayed alive across the 00:58 and 00:59 alarms; once things were quiet again, 01:00 ran in a new one (`6d9998d3`). So whether the worker survives depends on activity: code must work either way | **Confirmed.** In-memory state does not survive between events. Use `chrome.alarms` and `chrome.storage.local` |
| V1/V2 (with permission) | Behaviour after granting `http://127.0.0.1:8000/*` | Lab tab: `chrome.permissions.request` → Allow, then probes from the lab tab and the popup | All three probes → 200, **including `POST /wrong/probe`**, whose CORS rule allows only a fake origin. The server log shows **no preflight** for it after the grant: `OPTIONS /wrong/probe` at 06:57:57 and 06:58:17 (before), then just `POST /wrong/probe` at 06:58:22 and 06:58:38 (after) | **Confirmed: a host permission switches CORS off for the extension.** The server's allowlist then only stops *other* origins. The API key is the real protection (D6, interview answer) |
| V4 | Selection survives opening the popup; selection inside a `<textarea>` | Automated over Chrome's debugging pipe: real mouse-drag input events select text, then `chrome.action.openPopup()` opens the spike popup, which captures as usual. The page's selection was read before and after. Two runs, fresh profile | **Paragraph:** the dragged words were selected before; after the popup opened the page had lost focus (`hasFocus: false`), but the selection was intact, and the popup captured exactly those words. **Textarea:** same result. `fieldSelection` held the words, and on Chrome 159 `window.getSelection().toString()` returned them too | **Confirmed.** Opening the popup does not clear the selection, so pull-on-open (D4) works. The earlier empty captures had nothing selected at the moment of the click. Keep the `textarea`/`input` fallback (`selectionStart`/`selectionEnd`): it costs little and doesn't rely on `getSelection()` covering form fields. Caveat: the popup was opened by `openPopup()`, not a mouse click on the toolbar icon |
| V8 | `storage.local.setAccessLevel`; can a content script read `chrome.storage.local`? | Content script reads a value the service worker stored; the lab calls `chrome.storage.local.setAccessLevel({accessLevel: "TRUSTED_CONTEXTS"})`; the content script reads again | Before: `readable: true`, and it **saw the value**. `setAccessLevel` on `local` → `{ok: true}`. After: `Error: Access to storage is not allowed from this context.` | **Confirmed.** By default a content script can read the stored API key. Call `setAccessLevel(TRUSTED_CONTEXTS)` in the service worker's `onInstalled` and `onStartup`, and say so in the README's security section |
| V12 | A top-level `const` from `shared/constants.js` is visible in the content script and the service worker | Content script reports `constantsVisible`. The service worker uses `SPIKE` after `importScripts("/shared/constants.js")` | Content script: `constantsVisible: true`. Service worker: read `SPIKE.API_BASE` and `SPIKE.ALARM_NAME` from the imported file. The absolute `/shared/…` path worked from `background/` | **Confirmed.** One classic constants file serves all three contexts |

## Not run myself (from docs or reasoning)
- Behaviour on Chrome versions other than 159, and with enterprise policies.

## Supabase REST checks V9 and V10

Run on 2026-12-19 at 16:29:22 UTC with curl 8.13.0 against the live project. The initial lookup before setup returned HTTP 404 (PGRST205). The Supabase SQL Editor then confirmed successful creation of `public.captured_items` with a UUID primary key, RLS enabled and SELECT, INSERT, UPDATE and DELETE granted to `service_role`.

All REST requests used the secret from the ignored `backend/.env` only in the `apikey` header. No `Authorization` header was sent. The test used synthetic data and UUID `06c3aaef-d68f-463c-9d59-7fe8c4be5cce`. Every read and delete filtered on that UUID.

| Check | Request | HTTP | Observed result |
|---|---|---|---|
| Baseline | GET by ID | 200 | 0 rows |
| V9 | POST /rest/v1/captured_items?on_conflict=id | 201 | Insert accepted |
| V10 | Repeat identical POST | 200 | Upsert accepted |
| V10 | GET by ID | 200 | Exactly 1 matching row |
| V10 | DELETE by ID, then GET | 204, 200 | 0 rows |
| V10 | Repeat DELETE, then GET | 204, 200 | 0 rows |

**V9 and V10 passed.** Both POSTs used `Prefer: resolution=merge-duplicates,return=minimal`. Replaying the upsert left one row. Deleting the missing row succeeded. No test row remains. These direct REST checks cover the storage service only. The application retry worker still needs a failure and recovery demo.

## Leafmark application verification · 2026-12-19

The earlier Chrome 159 entries concern the separate spike. The checks below
exercise the application under `phase-9-chrome-extension/`. Test fixtures
used synthetic text. No credentials are included.

| Check | Evidence | Result |
|---|---|---|
| Backend | Python 3.13.17, FastAPI 0.168.3, SQLAlchemy 2.0.59, httpx 0.28.1. Ran `python -m pytest` with coverage and real temporary SQLite files | 45 passed, 97.08% statement coverage. Services 100%, mirror 100%, worker 92%. Starlette emitted one deprecation warning about its httpx TestClient adapter. |
| API and security | Tested health, both accepted rotation slots, missing and wrong keys, foreign and allowed preflights, validation, pagination, three concurrent submissions, deletes and stale replays | Passed. One new row and two replays for three concurrent requests. |
| V11 | Tested a handled 401 and an unhandled exception on a test-only route with the extension origin | The 401 included the allow-origin header. The unhandled 500 omitted it. |
| Worker | Forced two failures and success without a restart, one failure then restart, 401, attempt exhaustion, stale acknowledgment after cancellation, transport timeout, status mapping, Retry-After, jitter and cap | Passed. A cancelled upload could not overwrite its cancellation. |
| Live recovery | [Annotated failure log and third-party write proof](failure-test-log.md) | Local 201 during simulated outage, three durable failures, real Supabase success on attempt four after app restart, one row independently verified, mirrored delete verified. |
| Python standards | Ruff format and lint, strict mypy with explicit Any prohibited, pip check, AST size scan | Passed across 43 Python files. Function bodies at most seven lines excluding signatures. Files at most 100 lines. |
| Extension | Node 26.15, `npm test` in popup-prototype, jsdom with simulated Chrome storage, alarms, tab messaging and worker restart | 7 passed. Checked permissions, text rendering, title fallback, auth rejection and recovery, missing key, length limit, offline replay and 422. |
| Loopback integration | Started Uvicorn on 127.0.0.1:8000 with a disposable database and substitute mirror. Used the popup scripts in jsdom with real HTTP after an explicit preflight | Origin matched, Save succeeded, authenticated GET returned the same UUID and text, DELETE returned 204. Server stopped. |
| V13 local | `npm run build` with strict TypeScript, Vite development server and `npm audit` | Production build passed. The shared extension stylesheet returned HTTP 200 and contained the popup rules. Zero reported npm vulnerabilities. |
| Packaging | Extension-only archive has manifest.json at its root. Submission includes source, setup, SQL, placeholder configuration, tests, gallery and evidence. | See package checks below. |

### Remaining manual checks

- The application now has real Chrome coverage below. A physical toolbar click in a personal profile was outside the automated run.
- V13 passed on Vercel. See the production verification below.
- No GitHub publication, PR, email or video was made. The annotated log is the failure demonstration and third-party write evidence.

### Package checks

- `phase-9-extension.zip` has 14 files. The manifest is at the archive root.
  Verified the ID derived from the public key against the API origin, checked
  manifest references, and ran Node syntax checks on all shipped scripts.
- `Phase-9-Submission.zip` originally had 80 entries including the extension ZIP.
  Both archives passed CRC and byte-for-byte comparison with the inputs.
  The input scan excluded local environments, databases, dependencies,
  private keys and generated builds. It found neither configured secret.
- `git check-ignore -v backend/.env` matched the nested project ignore
  rule on line 2. The example configuration is present in the submission.

## Packaged extension in Google Chrome · 2026-12-19

Two isolated headless runs used installed Chrome 159.0.8154.112, an unpacked
copy of the extension ZIP and a synthetic HTTPS document. Puppeteer opened
the actual action popup via chrome.action.openPopup(). Chrome provided the
content script, message delivery, local storage, service worker and alarm.
Uvicorn used a separate SQLite file and temporary credentials per run.
The mirror client simulated two connection failures and then accepted
delivery. Actual Supabase recovery is documented in the separate failure log.

| Scenario | Observed on the rebuilt ZIP |
|---|---|
| API stopped | Selected “Offline selection”, saved, saw 1 waiting, recorded the outbox UUID and closed the popup. |
| Automatic replay | Started Uvicorn without reopening the popup or manually firing an alarm. The one-minute alarm delivered UUID 21116964-90bc-4656-8677-13c5fa90bb74. The stored text and UUID matched. |
| Mirror retry | Job 1 recorded ConnectError with delays 1.040 s and 2.187 s. GET /items showed pending attempts 1 and 2, then succeeded on attempt 3. |
| Reopen and save online | Zero waiting. Cleared the selection and saved the fallback title “Test title”. Exactly two rows existed. |
| Key rejection and recovery | A wrong key produced auth.rejected and 1 waiting with the API still at two rows. Correcting the key delivered the same queued UUID, giving exactly three rows and zero waiting. |

**Fix verified.** Background delivery formerly removed the queue entry but
left the original offline result in Recent captures. The worker now updates
that history row by UUID under the existing delivery lock. Reopening the
popup showed “Saved, mirror queued” for the recovered entry. All seven
JavaScript tests passed, including the new history assertion.

Previous extension ZIP SHA-256
`5B5C2AF538DF28D2E836CC1CF7991CFB86FCE722E7C9BC8603B031F1467756F2`.
The final review below supersedes this build. These checks verify alarm delivery
after popup closure without asserting that Chrome suspended the worker.

## Final assessment review · 2026-12-19

[Phase 9 rubric](https://freezing-mask-af3.notion.site/Practical-Assignment-37cd52f73f1a80dd9cfde4396ab2d31f#37cd52f73f1a813f9707f0fdf1b414a8)
and PHASE-9-PLAN.md reviewed. The weights below identify grading categories,
not awarded marks. This section supersedes earlier test totals and hashes.

| Category | Weight | Final evidence |
|---|---:|---|
| MV3 extension | 8 | Real Chrome 159 retest using the unpacked final ZIP. Selection saved with the API off, popup closed, alarm replayed the original ID. Title fallback saved online. Nine extension tests passed. |
| Backend | 8 | Four endpoints, validation, transactional SQLite, concurrent replay and cancellation tests. 56 tests passed from extracted source without a local .env using the installed virtual environment. Coverage 96.83%. |
| Persistent storage | 4 | Prior live Supabase REST verification V9/V10 and [worker write and delete evidence](failure-test-log.md). Latest Chrome retest used a controlled mirror substitute. |
| CORS and auth | 3 | Exact origin, preflight, mandatory API key, duplicate header rejection, authentication before JSON parsing. Chrome recovered after correcting a rejected key. |
| Retry and demonstration | 4 | [Annotated failure and recovery](failure-test-log.md), restart tests, capped backoff and operator requeue. Final Chrome run recorded job 1, UUID e3a21699-a726-44b6-a987-608832d7aaa6, retry delays 1.726 and 1.972 seconds, succeeded on attempt 3. |
| Documentation | 3 | [Setup, architecture, curl, retry, security, rotation and storage rationale](../backend/README.md). The annotated log serves as the permitted proof and failure demonstration. |

### Changes and checks

- Isolated delivery locks by UUID so older retries cannot block a new save.
  Serialized credential updates, ignored obsolete authentication failures
  and verified that successful replay clears a stale rejection. Truncated
  title metadata by Unicode code point.
- Converted HTTP response decoding errors to retryable failures, included
  temporary gateway statuses and capped date-based retry hints. The ten-try
  limit remains. A local recovery command can retry an eligible dead job
  without resubmitting its payload or restoring a deleted snapshot.
- Ruff and strict mypy passed for 46 Python files. The size scan counted
  function bodies separately from declarations and decorators. Starlette
  still warns about the httpx test adapter. TypeScript and Vite built.
- The extension archive contains 14 files with the manifest at root.
  SHA-256 FC834199DC5BD726C219493604043CFDC2158301EDC66C4D9FBE10DEB62312FE.
  The 83-entry submission includes this unchanged ZIP. Archive verification
  checked CRCs, source bytes, configured secrets and excluded local files.
- No Git commit, push, PR or status email was performed.
  The public gallery is an extra plan item. The assignment permits a
  vanilla extension and log-based proof. Publication and reporting remain
  separate submission tasks.

## V13 · Production gallery verified on 2026-12-19

[Leafmark popup gallery](https://leafmark-phase-9.vercel.app/) is public.
Vercel reported Ready for deployment `dpl_B8rxQfU9HpJbwVK4LU6r2s5kmWZc`.

- Built the gallery locally with TypeScript and Vite 7.3.8 so the shared
  extension stylesheet was included. Published only the three static files
  via a prebuilt production deployment. The scan found no configured keys,
  Supabase project address or local API endpoint in those files.
- Anonymous GET requests returned HTTP 200 for the HTML, CSS and JavaScript.
  Each response matched the corresponding local build file byte for byte.
- Opened the production URL in a fresh browser tab. All eight states rendered,
  including the offline queue, rejected key, validation and reload states.
  The sample key input was disabled. The prototype does not save captures.
- Disconnected the automatically linked parent repository and confirmed the
  Vercel project has no Git link. The public gallery remained available.
- Regenerated the submission ZIP with the live link in both READMEs and
  this log. The tested extension archive remains unchanged.

## Popup redesign and live gallery — 2026-12-20

- Chrome 159 loaded the unpacked extension ZIP in an isolated profile. Confirmed
  the corrected 370 px width, selection and title previews, character count,
  offline queue, manual retry with the original UUID, history update and
  rejected key recovery. A local stub failed twice and succeeded on attempt
  three. This run did not use production Supabase.
- All 10 extension tests passed, including alarm replay and the new manual
  retry regression. TypeScript and the production Vite build passed.
- Tested the local build and [public gallery](https://leafmark-phase-9.vercel.app/)
  in Chrome at 1440, 1280, 390 and 320 CSS pixels. No horizontal overflow.
  Selected all eight states and verified save, simulated offline retry,
  demo key recovery, reset, copy feedback and help. Vercel reported no Git link.
- Checked the build for configured secrets before upload. Verified ZIP contents
  against source files and included the tested extension ZIP in the submission.

## Live Chrome and Supabase recovery — 2026-12-29

Codex loaded the updated extension ZIP into a separate Chrome 159
profile on Windows and used a temporary SQLite database. One synthetic
capture came from selected text in the actual popup. Its ID was
`04b6e620-d8cd-4fa5-a2e0-252a8e551399`.

| Check | Observed result |
|---|---|
| Local save during a controlled outage | The item was saved in SQLite. A test-only HTTP request hook raised a connection error before outbound mirror writes. |
| Durable retry queue | After five failed attempts the job was still pending, with a later retry scheduled. A direct Supabase lookup returned no matching row before recovery. |
| Recovery after restart | The backend reopened the same SQLite database with the simulated outage lifted. Attempt six succeeded without another Save action in Chrome. |
| Independent live check | A direct Supabase REST GET found exactly one row with the expected capture ID and text. |
| Remote cleanup | A direct Supabase REST DELETE returned HTTP 204. A follow-up GET for the same ID returned an empty list. |

### DNS and test scope

The Windows resolver could not resolve the configured Supabase hostname
(`getaddrinfo` error 11001). Public DNS-over-HTTPS returned IPv4 answers
for the hostname. The temporary Python test harness used those addresses
only for resolution of that hostname. HTTPS continued to use the
original hostname and TLS certificate verification. No hosts file, OS DNS
setting, application configuration or packaged source was changed.

One independent read timed out after the worker reported success. A
later direct REST request through the other public DNS answer confirmed
the row and cleanup. Normal hostname resolution on the test PC remained
unverified after the run. This was an assistant-run test.


### Submission evidence check

Codex reopened the preserved test SQLite file in read-only mode. The
capture and its mirror job still matched the run above. The stored job
was succeeded on attempt six, with no error or retry scheduled.

A fresh, read-only Supabase REST GET filtered to the synthetic capture ID
returned HTTP 200 and an empty list, confirming the earlier cleanup.
This follow-up used the Windows default resolver successfully. The
temporary DNS workaround described above was used during the earlier
run. The follow-up did not create or modify remote records. No
independent candidate re-test is claimed.

## Final review regression checks

The final fixes restore the manual retry button after a rejected queue
operation and load validated non-secret defaults from backend/config.json.
The backend tests verify environment override precedence and reject
credentials in the JSON file.

Codex ran 58 backend tests with 96.86% coverage, 11 extension tests and
the TypeScript and Vite production build. In a separate Chrome 159
profile, a controlled queue error displayed the storage error message
and restored the Retry now button. The automated retry regression also
confirmed the capture remained queued. This run made no live Supabase
write. See the earlier live evidence for the successful mirror and cleanup.

## Delayed upsert regression

The deletion migration was tested in a local PostgreSQL engine. The
regression reproduced resurrection without the trigger and passed with
the trigger enabled. Normal upsert, repeated delete, migration reapply,
and restricted delete RPC permissions passed. The updated backend
passed 58 tests at 96.87% coverage. The extension passed 11 tests and
the prototype production build succeeded.

These checks did not apply the migration to the live Supabase project.
The earlier live evidence in this document predates the migration.
