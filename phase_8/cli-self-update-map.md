# mycli self-update

## 1. Update trigger
- mycli update requests fresh metadata and installs only on demand.
- CACHE/update-check.json records attempts before the 2 s startup check, once per 24 h.
- Show “1.4.0 available — run mycli update” on an interactive terminal.
- Skip startup checks in CI, on redirected output or with MYCLI_NO_UPDATE_CHECK=1.
- Skip cron and Task Scheduler. The 24 h startup check already covers active users.
- Version("1.10.0") > Version("1.9.0") with packaging.version, unlike string ordering.

## 2. Version source
- Read importlib.metadata.version("mycli") inside the active environment.
- Compare with state.json. A wheel need not contain pyproject.toml.
- Verify mycli-release.json against its GitHub digest. Match the tag, wheel and SHA-256.
- Read schema and min_launcher from format 1. If incompatible, stop and use the trusted installer.
- GET https://api.github.com/repos/owner/mycli/releases/latest
- Require HTTP 200 with tag_name, body and assets. A 304 has no body.
- mycli update accepts only newer stable vX.Y.Z tags. Exclude drafts and previews. Repair uses its recorded tag.
- Repair only a recorded good tag via GET /repos/owner/mycli/releases/tags/v1.3.0.

## 3. Fetch strategy
- For the 1.4.0 example match one uploaded mycli-1.4.0-py3-none-any.whl by name, ID, size and digest.
- Stream browser_download_url into ROOT/staging/b2/*.whl.part with a 10 s read timeout.
- Retry transient errors three times after 1, 2 and 4 s. Respect Retry-After on limits.
- Range: bytes=N- requires 206 and a matching Content-Range for the same asset.
- HTTP 200 replaces the partial file. For 416 check completeness or start over.
- Avoid git pull with local edits and pip install --upgrade git+https://github.com/owner/mycli.git on a moving branch.

## 4. Integrity and trust
- Pin owner/mycli in the launcher. Ignore forks and configured Git remotes.
- Require HTTPS and TLS validation at every hop. Allow github.com and release-assets.githubusercontent.com for assets.
- Match exact length and "sha256:" + h.hexdigest() against assets[].digest.
- Reject missing digests or conflicting SHA256SUMS. Retry a byte mismatch once from zero.
- Rename .part to .whl before optional gh attestation verify FILE --repo owner/mycli.
- Same-release hashes cannot protect against a compromised publisher. Only the public key ships in bin/mycli.

## 5. Safe application
- ROOT is %LOCALAPPDATA%\mycli on Windows or ~/.local/share/mycli on Linux.
- The stable launcher holds update.lock via msvcrt.locking or fcntl.flock for every command.
- After asset selection, disk_usage(ROOT) must cover the wheel, venv, unpacking, config and margin.
- BASE -m venv ENV creates versions/1.4.0-b2 in place. Never move a running .exe.
- PY -m pip install --no-index --no-deps WHEEL then PY -m pip check for this dependency-free release.
- APP --version must exit 0 and print 1.4.0 within 10 s without migration or cleanup.
- Copy configs/a1/config.toml to b2. Record pending=b2 in state.json with a1 still active.

## 6. Restart and commit
- subprocess.run starts APP --post-update --config CFG once. The launcher keeps the lock.
- Migrate only b2’s config.toml, reopen it and run a local health check.
- Within 30 s check exit 0, the manifest schema and READY 1.4.0 schema=3 for this example. Never replay update.
- Flush, fsync and os.replace state.json with active=b2, previous=a1 and pending=null.
- Print the GitHub release body as safe text. Clear CACHE/data and preserve update-check.json.
- Use user_cache_dir("mycli", appauthor=False). Retire only owned, idle paths under update.lock.

## 7. Failures and rollback
- Timeout or short body → resume by asset ID. Bad SHA-256 twice → stop before install.
- Busy update.lock → retry later. PermissionError or ENOSPC → stop and preserve the active pair.
- Failed smoke test → keep a1. Interrupted migration → clear pending and quarantine the target in state.json.
- state.json blocks version + SHA-256 across attempt IDs. Keep the reason until a successful retry.
- mycli update --retry 1.4.0 → check the digest and type RETRY 1.4.0 once. Changed bytes require a new tag.
- mycli rollback runs in the stable launcher even if the active package cannot import.
- Check the previous APP --version and --check-config before replacing state.json on either OS.
- Missing environment → mycli repair --version 1.3.0 with the saved good config. Missing config → restore backup.
- Repair checks the saved SHA-256 and schema. Set previous=null in state.json and quarantine the failed pair.

## 8. Permissions
- Check ROOT/install.json and the resolved launcher owner before opening update.lock.
- Managed user install → mycli update without admin rights.
- User-owned venv → its own python -m pip install --upgrade WHEEL, run by the user.
- Protected /usr/local/bin or C:\Program Files → stop and refer to the administrator.
- Never elevate downloaded code with sudo or bypass externally managed Python protections.
- Return nonzero on PermissionError. Do not delete a busy update.lock.

## 9. Distribution channels
- GitHub wheel + mycli update suits internal tools that manage their own rollback.
- GitHub binary → versioned files and a selector. Two renames can leave mycli.exe missing.
- pip install --upgrade WHEEL → user-managed libraries and virtual environments.
- pipx upgrade mycli → isolated Python CLI installed through pipx.
- brew upgrade mycli → Homebrew formula on macOS or Linux.
- npm update -g mycli → corresponding global Node package.

## 10. Runbook path
- 0–1  Check install.json and update.lock, then fetch /releases/latest.
- 2–3  Compare Version values and stream the chosen wheel to staging/b2.
- 4–5  Verify SHA-256 and install into a fresh versions/1.4.0-b2.
- 6–7  Run APP --version, copy config.toml and record the trial.
- 8–9  Require READY before os.replace, then remove only disposable data.
- 10  Run mycli rollback outside the failed app. Use the previous environment and its own settings.
