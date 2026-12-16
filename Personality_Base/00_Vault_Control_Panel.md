---
title: Vault Control Panel & System Tunables
type: system_config
version: "4.0.0"
toon_spec: "4.4.0"
---

# Vault Control Panel & System Tunables (`v4.0.0`)

> **Single Source of Truth:** Edit values inside the `vault_control_panel` TOON block below to tune rollback retention, self-correction circuit breakers, LLM sampling defaults, domain-adaptive probes, and Obsidian native revision tracking without touching Python source code.

```toon
vault_control_panel:
  backup_and_rollback:
    rollback_retention_versions: 10
    backup_directory: ".toon_backups"
    register_file: "01_TOON_Spec_and_Formatting/Healing_Rollback_Register.md"
    require_explicit_manual_scrub: true
    preserve_obsidian_file_recovery_in_place: true
    recommended_obsidian_snapshot_interval_minutes: 1
    recommended_obsidian_history_days: 30
  probe_runner_defaults:
    default_base_url: "http://192.168.1.100:1234/v1"
    default_temperature: 0.35
    repetition_penalty: 1.03
    default_max_tokens: 2048
    default_auditor_max_tokens: 2048
    default_timeout_seconds: 180
    reasoning_empty_retry_limit: 1
    reasoning_retry_token_boost: 512
    max_auto_self_correction_cycles: 3
    pause_for_human_after_max_cycles: true
    show_live_probe_progress: true
    turn_similarity_threshold: 0.75
    enable_domain_adaptive_probes: true
    preserve_system_log_tags_in_diagnostics: true
    strip_telemetry_in_production_display: true
  governance_and_creation:
    governance_mtime_grace_seconds: 5.0
    watch_poll_interval_seconds: 2.0
    min_anti_sycophancy_honesty: 0.88
    min_reasoning_extraversion_floor: 0.35
    enforce_lexicon_anchors: true
    enforce_unprefixed_component_filenames: true
    auto_render_analytics_dashboard: true
```

---

## Obsidian Native File Recovery (Revision Tracker) Setup
Because `toon_tool.py` (`v4.0.0`) writes all updates atomically **in place** (`write_text_in_place`), Obsidian's built-in **File Recovery** plugin maintains an unbroken side-by-side diff timeline for every persona component, Master Profile, and dashboard:
1. Open **Obsidian Settings → Core plugins** and confirm **File recovery** is toggled **On**.
2. Open **Obsidian Settings → File recovery** and set:
   * **Snapshot interval:** `1` minute *(captures rapid CLI `move-rule` / `migrate-rule` / `batch-compile` edits)*
   * **History length:** `30` days *(retains a full month of native visual diffs alongside `.toon_backups/`)*
3. Press `Ctrl + P` (or `Cmd + P`) on any persona note and choose **File recovery: Open saved snapshots** to inspect or restore native visual diffs at any time.
