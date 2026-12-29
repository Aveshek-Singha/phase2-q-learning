# Failure and recovery evidence

On 19 December 2026, the development test ran the FastAPI app through
Starlette TestClient with a fresh file-backed SQLite database. The real HTTP mirror initially targeted
an unused local port with a random dummy credential. This simulated an
unreachable third party without interrupting other network users. After
three failures, the test restarted the app with the same SQLite file and
the live Supabase settings. No second POST was made. The production settings
validator only accepts Supabase HTTPS URLs. The local override was confined
to the test process.

The following excerpts omit repeated reads and use local time (UTC+06).
Every operation targeted synthetic UUID `8888eb6c-7d9c-4a70-a5cc-200c4776ca6c`.

### 1. Local commit during the outage

```text
Supabase GET 200 []
2026-12-19 22:37:07,263 item.saved item_id=8888eb6c-7d9c-4a70-a5cc-200c4776ca6c
POST /items 201
```

The first network failure came after the local commit and successful POST.

### 2. Failure recorded and retries scheduled

```text
2026-12-19 22:37:09,386 mirror.attempt_failed item_id=8888eb6c-7d9c-4a70-a5cc-200c4776ca6c job_id=1 attempt=1 delay=1.880 error=ConnectError
2026-12-19 22:37:13,558 mirror.attempt_failed item_id=8888eb6c-7d9c-4a70-a5cc-200c4776ca6c job_id=1 attempt=2 delay=2.370 error=ConnectError
2026-12-19 22:37:18,724 mirror.attempt_failed item_id=8888eb6c-7d9c-4a70-a5cc-200c4776ca6c job_id=1 attempt=3 delay=5.159 error=ConnectError
GET /items {'status': 'pending', 'attempts': 3, 'last_error': 'ConnectError', 'next_attempt_at': '2026-12-19T16:37:23.883844Z'}
```

The delays fall within the 1–2, 2–4 and 4–8 second jitter windows.
Elapsed time between log entries includes connection attempts and polling.

### 3. Recovery and independent proof of the write

```text
2026-12-19 22:37:24,437 mirror.succeeded item_id=8888eb6c-7d9c-4a70-a5cc-200c4776ca6c job_id=1 attempt=4 delay=0.000 error=None
GET /items {'status': 'succeeded', 'attempts': 4, 'last_error': None, 'next_attempt_at': None}
Supabase GET 200 [{'id': '8888eb6c-7d9c-4a70-a5cc-200c4776ca6c'}]
```

The resumed worker delivered job 1. A direct REST query of
`captured_items` filtered by that ID returned exactly one row.

### 4. Cleanup

```text
2026-12-19 22:37:24,959 item.deleted item_id=8888eb6c-7d9c-4a70-a5cc-200c4776ca6c
DELETE 204
2026-12-19 22:37:25,238 mirror.succeeded item_id=8888eb6c-7d9c-4a70-a5cc-200c4776ca6c job_id=2 attempt=1 delay=0.000 error=None
Supabase GET 200 []
```

The worker removed the test row from Supabase. The last query checked
only that UUID.


## Follow-up with the updated Chrome extension

The [live Chrome and Supabase recovery run](verification-log.md#live-chrome-and-supabase-recovery--2026-12-29)
used a different synthetic capture. Codex saved selected text through the
popup while the test harness blocked mirror writes. The SQLite job remained
pending after five failed attempts. After the backend restarted against
the same database, attempt six succeeded. A direct Supabase GET found
exactly one matching row by ID and text. Direct REST cleanup returned 204,
and a final GET returned an empty list.

The retry fixture simulated the outage. Recovery used the real Supabase
project. The verification log documents the temporary DNS workaround
and the follow-up read-only check.
