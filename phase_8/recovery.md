# Recovery commands for Step 10

[Return to the runbook](cli-self-update-steps.md). Run recovery through the stable launcher under the Step 0 lock. Keep the original settings until recovery succeeds.

**Repair procedure when the previous environment is missing**

1. Under the launcher lock, persist the recovery-only marker for the broken active ID. Use the recorded known-good release and saved configuration. The launcher reads `GET /repos/owner/mycli/releases/tags/v1.3.0` unconditionally. Require the recorded known-good tag and its original wheel digest. Compare the recorded digest with both fresh metadata and the downloaded bytes. A matching tag alone is insufficient.
2. Apply the manifest, stable asset and space checks from [the release contract](installation-contract.md#release-checks-for-step-2), then Steps 3–8 using the saved good config as the source. Skip the ordinary “newer only” comparison. Never automatically retry a quarantined repair target. Stop and restore a trusted backup in that case.
3. On repair success, make one atomic state replacement that activates the repaired pair, clears previous, pending and the recovery-only marker, and quarantines the broken pair. Never publish the broken pair as previous, even temporarily. On failure retain the recovery-only marker and all recovery files. If no trusted config survives, restore a known-good backup first. Never invent a replacement configuration.

**Direct Windows recovery in PowerShell**

```powershell
& "$env:LOCALAPPDATA\mycli\bin\mycli.exe" rollback
```

**Direct Linux recovery**

```sh
"$HOME/.local/share/mycli/bin/mycli" rollback
```

If the previous environment is missing, use the same stable launcher with `repair --version 1.3.0` in place of `rollback`. These commands assume the stable launcher itself is intact. For a missing launcher, restore the original trusted installer and managed state from backup.
