# How mycli updates itself from GitHub

**Design runbook · Phase 8**

[Mind map](cli-self-update.pdf) · [Verification log](verification-log.md) · [Reflection](reflection.md)

The safety rule is simple. A release earns its place as the working version only after it starts with its own copy of the configuration. If it cannot start, a separate launcher can put the last working pair back.

Read the [installation contract, release rules and channel comparison](installation-contract.md) first. The example moves from 1.3.0 to 1.4.0. Each version has its own environment and settings. Only the stable launcher changes the active pair. For every state write use the contract's same-directory replacement procedure.

## Procedure

### Step 0 · Check ownership and serialize work

- **What happens:** Read the installer record before writing anything. Only the stable launcher in the managed root may self-update. For simplicity, this design runs one command at a time, including normal commands, cleanup and recovery.
- **Command / API:** Validate the resolved launcher path, owner and `install.json`. Open the persistent `update.lock` file in binary read/write mode. The installer initializes it with one byte. Seek to offset zero. Lock byte zero with `msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)` on Windows or take `fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)` on Linux. Hold it until all children exit and state is saved. Launch children directly, never through the PATH launcher.
- **What can go wrong:** Another terminal holds the lock, the root is protected, the install belongs to another manager, or a prior process left a pending trial.
- **How to recover:** On contention return a busy status and retry later. Do not delete the lock file. On denied access or unknown ownership, exit nonzero and use the [channel table](installation-contract.md#who-owns-each-installation). Resolve a pending trial through Step 10 first. While a recovery-only marker is set, refuse normal commands and allow launcher recovery. If a child could have survived the launcher, confirm it has exited before touching its files. When uncertain, defer maintenance and require a restart of the machine before retrying. Release the lock in a `finally` block on every normal exit.

### Step 1 · Read the installed version and fetch release metadata

- **What happens:** `mycli update` always asks for fresh release metadata. An ordinary interactive start may display “1.4.0 available — run mycli update” at most once per 24 hours. It never installs automatically. Skip notifications in CI, on noninteractive output or with `MYCLI_NO_UPDATE_CHECK=1`. A scheduled task would duplicate this check.
- **Command / API:** Read `importlib.metadata.version("mycli")` with the active environment's Python and compare it with the state record. The installed distribution supplies the version, even without a source checkout. Request `GET https://api.github.com/repos/owner/mycli/releases/latest` with `Accept: application/vnd.github+json`. Supply no conditional headers for update or repair. Allow 2 seconds for a notification and 10 seconds for a manual check.
- **What can go wrong:** Missing metadata, timeout, absent release, rate limiting or a bodyless `304`. A cached tag cannot supply asset URLs or checksums.
- **How to recover:** Write the notification attempt time to `CACHE/update-check.json` before the request, even for failures. Skip the check if that write fails. Log notification failures and continue the user's command. A manual request needs a complete `200` response. Retry an unexpected `304` once unconditionally, then stop. For rate limits honor `Retry-After` or, with zero quota, `X-RateLimit-Reset`. Otherwise wait at least a minute for secondary limits. Report other errors without changing versions. If the active environment is broken, use Step 10 directly.

### Step 2 · Select a stable version and check space
Follow the [manifest and retry rules](installation-contract.md#release-checks-for-step-2). Substitute the selected version and schema in every later check.

- **What happens:** Accept only canonical `vX.Y.Z` tags with three ASCII decimal components without leading zeros except for zero itself. Reject drafts, prereleases and malformed tags. No preview channel is offered. Exit successfully when an ordinary update is equal to or older than the active version.
- **Command / API:** Parse with `packaging.version.Version` after validating the tag. Compare versions numerically. Require exactly one uploaded asset named `mycli-1.4.0-py3-none-any.whl` for the selected version. Record its ID, positive size, digest and download URL. Check `shutil.disk_usage(ROOT).free` against the wheel size plus space for the environment, unpacked files, configuration copy and working margin. This example has no runtime dependencies.
- **What can go wrong:** The release has ambiguous assets, the version is quarantined after a failed trial, the interpreter is incompatible, or free space runs out despite the estimate.
- **How to recover:** Stop before downloading the wheel and explain the failure. Use the linked retry procedure for a quarantined release. On `PermissionError` or `ENOSPC` at any write, stop, retain the working pair and reclaim only confirmed disposable files. If a trial was recorded, use Step 10. Never elevate automatically.

### Step 3 · Download into a private staging directory

- **What happens:** Generate a unique attempt ID (here `b2`) and create its private staging directory. Stream the exact release asset to `ROOT/staging/b2/mycli-1.4.0-py3-none-any.whl.part`. Save the asset ID, digest and size beside it.
- **Command / API:** Use `GET assets[].browser_download_url` with TLS verification. Apply Step 1 rate limits before retrying. Check the initial owner, repository, tag and file, then validate each redirect before following it. Permit HTTPS on port 443 only, with exact download hosts `github.com` and `release-assets.githubusercontent.com`. Limit redirects to five. Use a 10-second read timeout and at most three retries with 1, 2 and 4 seconds of backoff for transient errors.
- **What can go wrong:** A transfer stalls, the asset changes, a server ignores `Range` or the partial file is larger than expected.
- **How to recover:** For the same asset request `Range: bytes=N-` at the saved length. Append only on `206` with a matching start, valid end and expected total in `Content-Range`. On `200` truncate and write from zero. On `416` verify an already complete file or restart. Discard mismatched partials. Stop on an unsafe redirect or excessive bytes. Require exact length before Step 4. After retry exhaustion remove only this attempt's partial file and report failure.

### Step 4 · Verify the wheel before installation

- **What happens:** Confirm the downloaded bytes match the selected asset. A checksum from the same publisher detects corruption but cannot establish trust in a compromised publisher.
- **Command / API:** Read the partial file in chunks with `hashlib.sha256()`. Compare `"sha256:" + h.hexdigest()` with the exact asset's `digest`. Require a valid SHA-256 digest. If a release also supplies `SHA256SUMS`, fetch it under the same HTTPS rules and require one matching filename and identical hash. Rename the verified partial file to its final wheel filename in staging. If attestations are required by policy, run `gh attestation verify "<absolute-wheel-path>" --repo owner/mycli` on that file before installation.
- **What can go wrong:** Metadata is missing, two sources disagree, the file is corrupt or the required attestation fails.
- **How to recover:** Fail closed on missing or conflicting metadata and required verification failures. For a byte mismatch discard the file and allow one fresh download, then stop on another mismatch. For independent signatures, only the public verification key ships with the launcher. The publisher keeps the private signing key offline.

### Step 5 · Create a new environment beside the running one

- **What happens:** Reuse the ID allocated in Step 3 and create the environment directly at its final path. Moving an installed environment can break absolute interpreter paths in entry points. The old environment stays untouched.
- **Command / API:** Let `BASE` be the validated absolute interpreter, `ENV` the new directory, and `WHEEL` the verified path. Run `[BASE, "-m", "venv", ENV]`. Use `ENV\Scripts\python.exe` on Windows or `ENV/bin/python` on Linux as `PY`. Run `[PY, "-m", "pip", "install", "--no-index", "--no-deps", WHEEL]` followed by `[PY, "-m", "pip", "check"]`.
- **What can go wrong:** A directory already exists, pip fails, the wheel needs a different Python, or undeclared dependencies surface.
- **How to recover:** Abort on any nonzero result. Never overwrite an existing environment. Mark only this attempt's owned directory for cleanup after its processes exit. Reject a wheel that needs dependencies outside the agreed release format.

### Step 6 · Smoke-test without modifying user data

- **What happens:** Run the candidate by absolute path with startup checks, migrations and cleanup disabled. Confirm a minimal command works and the installed distribution matches the requested version.
- **Command / API:** `APP` is `ENV\Scripts\mycli.exe` or `ENV/bin/mycli`. Call `subprocess.run([APP, "--version"], timeout=10, capture_output=True, text=True)`. Require exit zero, output `1.4.0` after trimming and the same value from `importlib.metadata.version("mycli")` under `PY`.
- **What can go wrong:** Import failure, timeout, unexpected output, incorrect distribution or a broken entry point.
- **How to recover:** Wait for the child to exit, report its error and leave the active pair alone. Record the failed release and reason under Step 2. A version check does not prove the migration will work. Continue to the isolated trial only on success.

### Step 7 · Record a recoverable trial

- **What happens:** Keep the active environment and its original configuration together. Copy `configs/a1/config.toml` to `configs/b2/config.toml`. The original is the rollback backup. Preserve any existing previous pair. Only the candidate sees the copied file.
- **Command / API:** Create the new private directory, copy and flush the configuration, then atomically write `state.json` with `pending=b2` and `active=a1` using the installation contract. During repair preserve the recovery-only marker. No user command sees b2 yet. The final swap follows a successful trial in Step 8.
- **What can go wrong:** A write fails or the launcher exits between recording the trial and completing the migration.
- **How to recover:** Read back state under the lock. If the old state remains, keep the existing dispatch policy. An ordinary update can still serve a1. If pending exists, use Step 10. Never guess success from a directory's existence or a leftover temporary file.

### Step 8 · Restart once, migrate and commit

- **What happens:** The launcher remains alive and starts the new program once in a dedicated mode. The child reads only b2's configuration, applies ordered, repeatable migrations, reopens the result and performs a local health check. No external data migration is part of this example.
- **Command / API:** Run `subprocess.run([APP, "--post-update", "--config", CFG], timeout=30, capture_output=True, text=True)` with the absolute b2 config path. Never replay `update`. Require zero exit and exactly `READY 1.4.0 schema=3` after trimming. Validate the saved schema. For an ordinary update publish `active=b2, previous=a1, pending=null` in one state replacement. For repair, use the single replacement described in the [repair procedure](recovery.md).
- **What can go wrong:** A child crashes before argument parsing, hangs, returns the wrong marker, or migration or publication fails.
- **How to recover:** Wait for the child to stop. Reread state. A pending trial goes to Step 10. If the selected pair was already accepted, do not rerun migration. A normal user command returning nonzero later is not a failed trial. After acceptance display the release `body` as plain text with terminal control characters removed and continue to Step 9.

### Step 9 · Clear disposable caches and clean up safely

- **What happens:** Keep both accepted pairs, any pending pair and quarantined files. Only the stable launcher performs maintenance under the same exclusive lock.
- **Command / API:** Set `CACHE = platformdirs.user_cache_dir("mycli", appauthor=False)` for all cache operations. Defaults are `%LOCALAPPDATA%\mycli\Cache` and `~/.cache/mycli`. Clear only `CACHE/data` after acceptance. Preserve `update-check.json`. Delete the completed attempt's staging files and only explicitly retired, installer-owned paths with `shutil.rmtree` after confirming no process is using them.
- **What can go wrong:** The cache is already absent, a running process holds a file, or another terminal requests cleanup.
- **How to recover:** Missing cache is harmless. Skip busy, unknown, linked or potentially active paths. Log cleanup failures and defer them to later locked maintenance. Never sweep all directories or undo a healthy release for a cache error.

### Step 10 · Recover without starting a broken release

- **What happens:** The launcher recognizes `mycli rollback` before loading any app code. It also handles interrupted trials on startup. This is the only step that restores a previously accepted pair.
- **Command / API:** For an interrupted trial, retain the pre-trial active and previous records, quarantine its version and digest with the failure reason and clear pending in a single state write. After a failed or interrupted repair, retain the recovery-only marker until recovery succeeds. For manual rollback, validate the previous environment and its matching configuration with read-only `[APP, "--version"]` and `[APP, "--check-config", "--config", CFG]` for that pair, then atomically make that pair active and clear previous. Quarantine the rejected version and digest with the rollback reason. A second rollback with no previous pair stops safely.
- **What can go wrong:** The current app cannot import, the previous environment is missing, or its configuration is damaged. Rolling back also returns to the previous settings. Retain later edits for manual reconciliation.
- **How to recover:** Use the independent launcher commands linked below. If the previous environment is missing, repair only from a trusted version record and a surviving validated config. If neither a usable config nor its backup exists, stop and report which file is missing.

For missing environments, see [repair and direct launcher commands](recovery.md). If the state file itself is unreadable, restore a trusted backup before running any application.
