# Launcher and release contract

[Return to the numbered procedure](cli-self-update-steps.md).

## Installation contract

This example upgrades **1.3.0 to 1.4.0**. The proposed commands describe a design. The separate verification log records checks that use a disposable package and a real public release for different purposes.

- The installer puts a small, stable launcher on PATH. It includes its own Python runtime, `packaging` and `platformdirs`. It handles `update`, `rollback` and `repair` itself, before importing or starting the application. An app update never replaces the launcher.
- The launcher pins the publisher at build time. `owner/mycli` is the example repository name. Only this GitHub repository supplies assets. Ignore local Git remotes, forks, environment overrides and alternate servers.
- This example publishes one dependency-free, pure Python wheel per stable release. The installer records an absolute, trusted Python 3.13 path for building environments. The launcher checks that interpreter before use. Apps with dependencies need a different release contract with pinned, hashed dependencies.
- Use absolute paths below the installer-owned user directory. `ROOT` is `%LOCALAPPDATA%\mycli` on Windows or `~/.local/share/mycli` on Linux. Resolve it once. Pass argument lists to subprocesses with `shell=False` so paths containing spaces stay intact.

```text
ROOT/
  bin/mycli.exe or bin/mycli     stable launcher on PATH
  install.json                   ownership, root and base interpreter
  update.lock                    shared by all launcher invocations
  state.json                     active, previous, pending and failed releases
  versions/1.3.0-a1/             old virtual environment
  versions/1.4.0-b2/             new environment in its final location
  configs/a1/config.toml         settings paired with the old environment
  configs/b2/config.toml         independent copy for migration
  staging/b2/                    download and resume record
```

`a1` and `b2` abbreviate unique installation IDs. A pair records the version, ID, environment, configuration, accepted wheel SHA-256 and schema. The installer supplies the initial record. Before starting repair, persist a recovery-only marker for the broken active ID. The launcher refuses normal dispatch while this marker is set. The launcher passes the selected configuration path explicitly on every run. All state paths are derived from validated IDs inside ROOT. Never follow a link out of these directories.

**Release-specific checks.** In Steps 2–8 substitute the selected version and expected schema throughout. The examples use 1.3.0 with schema 2 and 1.4.0 with schema 3. [Step 2](cli-self-update-steps.md) reads the mapping from the release. The launcher knows the manifest format and its own version, so a new application version does not require changing a built-in list. The repair example expects `mycli-1.3.0-py3-none-any.whl`, `--version` output `1.3.0` and `READY 1.3.0 schema=2`. Use a new directory ID on every attempt.

**One pointer on both systems.** The launcher reads `state.json` on every start. Each state change writes a complete, validated temporary file beside it, flushes, calls `os.fsync`, closes it, then calls `os.replace(temp, state)`. Sync the parent directory where supported. This gives an atomic name change on a supported local filesystem. It cannot guarantee recovery from storage failure. If state is invalid, stop and restore a trusted backup of the managed directory before launching the application. If replacement reports an error, reread state under the lock before deciding whether the transition took effect.

| Checkpoint | Active | Previous | Pending | What a new launcher does |
|---|---|---|---|---|
| Ready | a1 | Earlier pair, if any | Empty | Run a1 |
| Trial | a1 | Unchanged | b2 | Recover through Step 10 before serving commands |
| Accepted | b2 | a1 | Empty | Run b2 with its own config |
| Rejected trial | a1 | Unchanged | Empty | Keep a1 and record the failure |
| Manual rollback after acceptance | a1 | Empty | Empty | Keep b2 out of rotation and retain its files for diagnosis |

## Release checks for Step 2

**Every release, including repair.** Each release includes exactly one uploaded `mycli-release.json`. Fetch it from the pinned release using Step 3’s HTTPS and redirect rules, with a 16 KiB limit. Require its exact API size and verify `sha256:` plus the SHA-256 hex digest of the raw bytes against that asset's GitHub digest **before parsing**. This trusts the same publisher as the wheel. Reject missing or duplicate fields, unknown formats and malformed values.

For example, a new release tagged `v1.4.1` can keep schema 3. The wheel digest below is illustrative.

```json
{
  "format": 1,
  "version": "1.4.1",
  "schema": 3,
  "min_launcher": "1.1.0",
  "wheel": "mycli-1.4.1-py3-none-any.whl",
  "digest": "sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
}
```

Require format 1, a positive integer schema, matching stable version and tag, and the exact selected wheel name and digest. Compare `Version(launcher_version)` with `Version(min_launcher)`. If too old or unable to read the format, stop before staging. Upgrade the launcher through the original trusted installer, preserve ROOT, then rerun `mycli update`. The launcher checks the child's readiness message and saved schema against this release's manifest. Repair also requires the recorded good digest and schema.

**Quarantine across attempts.** Store `failed` entries in `state.json` by the pair `(version, wheel SHA-256)`. Store reason, time and attempt ID as evidence. A fresh directory ID never clears the block. On a verified candidate's smoke-test or activation failure, interrupted trial or manual rollback, save the entry with the state transition. A network error alone does not quarantine a release.

Normal updates skip blocked pairs and report the reason. To retry the current latest release, run `mycli update --retry 1.4.0`. Require a terminal, show the reason and full digest, then require the operator to type `RETRY 1.4.0`. Reject a changed target, missing record, cancellation or noninteractive request. Bind the authorization to that exact pair for one attempt. Keep the block until the successful commit removes it. Refuse changed bytes under a quarantined version and require a new tag. A newer stable release with its own tag is eligible normally.

## Who owns each installation?

| Channel | Who updates it | Action and reason |
|---|---|---|
| Managed GitHub wheel | Stable launcher | `mycli update` suits an internal tool that owns its environments and rollback policy. |
| GitHub Releases binary | Separate installer or launcher | Standalone distribution. Two consecutive renames can leave no executable if the second fails. Reject in-place replacement. Keep versioned files and a separate selector instead. |
| pip in a user-managed environment | User with that environment's pip | For a verified wheel, run `python -m pip install --upgrade "/absolute/path/to/mycli-1.4.0-py3-none-any.whl"` with that environment's interpreter. Never assume the public package with a similar name is yours. |
| pipx | pipx | `pipx upgrade mycli` for a CLI installed from its configured source. |
| Homebrew | Homebrew | `brew upgrade mycli` for a managed formula. |
| npm | npm | `npm update -g mycli` for a corresponding global Node package. |
| Protected system install | Administrator or system package manager | For `/usr/local/bin` or `C:\Program Files`, stop and request an approved upgrade from the administrator. Do not run downloaded code with sudo or bypass externally managed Python protections. |

A Git checkout is suitable for developers. `git pull` may conflict with local edits, and `pip install --upgrade git+https://github.com/owner/mycli.git` builds from a moving source branch. Neither is the release path here.

## References

[GitHub release endpoints](https://docs.github.com/en/rest/releases/releases) · [Conditional requests](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api#use-conditional-requests) · [Rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api) · [HTTP Range](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Range) · [Virtual environments](https://docs.python.org/3/library/venv.html) · [Atomic replacement](https://docs.python.org/3/library/os.html#os.replace) · [Subprocesses](https://docs.python.org/3/library/subprocess.html) · [Secure pip installs](https://pip.pypa.io/en/stable/topics/secure-installs/) · [Cache paths](https://platformdirs.readthedocs.io/en/latest/api.html)
