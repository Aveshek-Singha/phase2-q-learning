# CLI self-update verification log

**19 December 2026 · Windows · CPython 3.13.17**
[Runbook](cli-self-update-steps.md) · [Editable map](cli-self-update.xmind) · [Reflection](reflection.md)

The AI assistant ran the checks below during the design review. They test individual mechanisms using a temporary Python harness. No candidate-run results have been reported. All observed outcomes below are from assistant-run checks. The proposed stable launcher, its command-line interface and the example GitHub repository are design elements. They were not deployed.

## 1. Can recovery work when the new application cannot even import?

**Experiment.** Build two tiny local wheels exposing `mycli`. Install each in a separate environment under a directory containing spaces. Simulate the stable launcher with a separate Python process that reads and replaces `state.json`. Give 1.3.0 its own schema-2 configuration and 1.4.0 a copy to migrate to schema 3.

| Runbook | Test and observed result | Consequence |
|---|---|---|
| 0 | One process locked byte zero with `msvcrt.locking`. A second received `PermissionError`, then acquired the lock after release. | Use the same lock for every entry point. File existence alone proves nothing. |
| 1–2 | `packaging` 26.2 compared 1.10.0 above 1.9.0. Text ordering gave the opposite result. A stable-tag filter rejected a preview, leading zero, incomplete version and nightly label. | Parse versions and accept a narrow stable format. |
| 5–6 | Both versions installed offline with `--no-index --no-deps`. `pip check` found no broken dependencies. `importlib.metadata.version("mycli")` and `mycli.exe --version` reported the same installed version in each environment. | Read installed metadata and test the actual entry point in place. |
| 7–8 | The child changed the copied configuration and then returned failure. The original remained schema 2. A deliberately slow child also timed out. | Keep the working environment and its config paired. The timeout probe used one second to simulate the runbook's 30-second deadline. |
| 7–8 | A child wrote incomplete temporary JSON and exited before replacement. The existing state remained readable with a pending trial. Repeating recovery kept the old pair. | Resolve the recorded pending trial before serving users. This was a process interruption. |
| 8 | The healthy child printed `READY 1.4.0 schema=3`. After one state replacement the selected executable reported 1.4.0. | Use one dedicated post-update launch and commit only after readiness. |
| 9 | `platformdirs` 4.10.0 with `appauthor=False` returned the documented Windows cache path. Removing a temporary data subfolder preserved `update-check.json`. | Derive both cache paths consistently and keep the notification record. |
| 10 | Forced an import failure in 1.4.0. Its own `rollback` invocation failed before argument parsing. The harness called the previous executable directly, checked the old config and selected 1.3.0 with schema 2. | Rollback must be independent of the application. |
| 10 | Simulated a new file under the same tag. Its digest differed from the saved one and was rejected. Reinstalled the original 1.3.0 wheel in a third environment and received `READY 1.3.0 schema=2`. The repair record quarantined b2 with no previous target. | A repair must check the old release's own bytes and schema. |

The fixtures used Python's `venv`, `subprocess.run`, `os.fsync` and `os.replace`. The comparison and cache probes used pip's bundled copies of packaging and platformdirs. The temporary environments were removed after the run.

## 2. Can a notification prevent the next update?

The assistant made public, unauthenticated GitHub requests. The [latest pipx release](https://api.github.com/repos/pypa/pipx/releases/latest) returned HTTP 200 and tag `1.21.8` during the run. The [fixed 1.21.5 release](https://api.github.com/repos/pypa/pipx/releases/tags/1.21.5) supplied a reproducible example asset. This is a Python zip application used only as download data. No downloaded code was run.

| Check | Observed result | Decision |
|---|---|---|
| Repeat the by-tag request with its ETag | `304`, zero body bytes. Reported remaining requests changed from 53 to 52. | Fetch full metadata for manual updates. A tag alone cannot supply asset details. |
| Request `bytes=0-499999` then `bytes=500000-` | Two `206` responses from `release-assets.githubusercontent.com` covered bytes 0–499999 and 500000–1089877. | Validate each range against local length and expected total. |
| Assemble `pipx.pyz` in memory | 1,089,878 bytes and a matching SHA-256. One changed byte and a truncated copy were both rejected. | Verify exact size and digest before installation. |
| Simulate a full `200` response, a wrong start offset and `416` | A full body replaced the partial one. Wrong offsets and incomplete out-of-range data were discarded. A complete file remained available for verification. | Append only to a confirmed matching transfer. |

Published digest for that asset at test time

```text
sha256:e9e7b6e179824caac1cc97210d357f1d65a4bb697d0c1d934bda3d0a418a1655
```

## 3. What if Windows refuses a write?

The assistant injected `ENOSPC` at the temporary file sync and `EACCES` at replacement in separate model runs. Both kept the original state record unchanged. Retrying without the injected error published the complete new record. No actual drive was filled and no system permissions were changed.

## 4. Future releases and failed retries

The AI assistant ran an offline model against the [Step 2 JSON example](installation-contract.md#release-checks-for-step-2). The fixture accepted 1.4.1 with schema 3 on launcher 1.1.0. It rejected launcher 1.0.9, altered manifest bytes, missing or duplicate fields, incompatible format, invalid schema, and mismatched versions, filenames or digests. These were synthetic inputs, separate from the live pipx requests.

The model blocked the same failed version and wheel digest after the attempt ID changed from b2 to c3. It refused noninteractive retries, cancelled retries and changed bytes under the blocked version. A confirmed retry that failed left the block in place. A simulated successful commit removed it. A new 1.4.1 release was eligible without clearing 1.4.0's record.

## 5. Limits of the evidence

- The tests used disposable fixtures and a model of the state changes. They did not run a production updater, its full startup logic or a real installer.
- Linux locking, abrupt power loss, live package-manager upgrades, actual storage exhaustion, signature verification and attestation policies were not exercised. The Linux lock follows the [Python fcntl documentation](https://docs.python.org/3/library/fcntl.html). Windows behavior is scoped to the test host.
- The earlier experiment on a copy of a Windows executable does not establish whether an arbitrary packaged CLI can be renamed while running. This design never needs to rename it.
- Release metadata and quotas can change. The observations above are from one run. [GitHub documents conditional requests](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api#use-conditional-requests) and [Python documents virtual environment portability](https://docs.python.org/3/library/venv.html#how-venvs-work).

## 6. A short check to repeat independently

On a computer with Python and pip, run `python -m pip check`. Record the exact output and the environment used. Then run `python -c "from importlib.metadata import version; print(version('pip'))"`. The first command checks whether installed packages have compatible declared dependencies. The second reports pip's version. This quick exercise illustrates the distinction in Steps 5–6. It does not exercise rollback.

## 7. Walkthrough questions

1. If a trial exits midway through a migration, which config file does the previous release read?
2. If the active package fails during import, which process parses `rollback`?
3. How can a matching release tag still lead to a rejected repair?
4. What happens when a second terminal starts during staging?
5. Why does a successful process-interruption test leave uncertainty about physical power loss?

## 8. Follow-up design review

The assistant checked the XMind archive against the map outline, rendered the PDF and verified the PNG. All 77 topic titles matched. A fresh two-part download of the fixed pipx asset reproduced its size and digest. A shortened copy and a one-byte change failed validation.

Separate Windows probes confirmed lock contention and acquisition after release. A disposable simulation selected the original schema-2 configuration after an import failure in the candidate. These checks exercise individual mechanisms. They do not establish production readiness or personal verification by the candidate.

## 9. Follow-up Windows wheel test

The assistant installed disposable mycli 1.3.0 and 1.4.0 wheels in separate virtual environments. Both passed pip check. Their command versions matched the installed package metadata.

| Scenario | Observed outcome |
|---|---|
| Migration error, timeout or wrong READY marker | The harness left 1.3.0 active and its schema-2 settings intact. |
| Successful readiness check | The harness selected 1.4.0 with schema 3 and retained 1.3.0 as previous. |
| Import failure after activation | The new entry point could not run rollback. The separate harness selected 1.3.0 after checking its original settings. |
| Repair fixture | A fresh environment installed the saved 1.3.0 wheel and passed readiness with a copy of the saved schema-2 settings. |

The tests exercised disposable fixtures. No production launcher or physical power-loss test was run.
