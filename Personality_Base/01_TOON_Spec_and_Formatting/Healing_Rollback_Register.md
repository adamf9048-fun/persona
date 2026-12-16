---
title: Self-Healing & Versioned Backup Rollback Register
type: rollback_register
version: "3.6.0"
status: active
target_folder: 01_TOON_Spec_and_Formatting
---

# Self-Healing & Versioned Backup Rollback Register
> **Retention Policy:** Controlled by `rollback_retention_versions` in [[00_Vault_Control_Panel]].
> **Restore Command:** `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py rollback --last`

| Timestamp | Scope | Version Tag | Original File | Backup Snapshot | Trigger Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-13 23:35:40 | `Aurora_diagnostics` | `v001_20261213_233540` | `04_Personality_Examples/Aurora/Aurora_Diagnostic_Report_v3.md` | `.toon_backups/Aurora_diagnostics/v001_20261213_233540/Aurora_Diagnostic_Report_v3.md` | Archived previous diagnostic report prior to new probe run |
