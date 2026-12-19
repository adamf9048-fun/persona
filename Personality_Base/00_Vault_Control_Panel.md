---
title: "Vault Control Panel & Global Configuration"
version: "4.5.3"
toon_spec: "4.4.0"
status: "active"
tags: [control-panel, config, endpoints, paths, governance]
---

# Vault Control Panel & Global Configuration (`v4.5.3`)

Centralized source of truth for network endpoints, model defaults, canonical directory roots, soft-group rules, and self-healing governance policies across the **Personality Base** vault.

---

## 1. Global Configuration Registry (TOON v4.4.0)

```toon
vault_config[1	]{config_id	version	persona_root	group_root	backup_dir	rollback_register}:
VLT-CFG-01	4.5.3	05_Personality_Directory/Personas	05_Personality_Directory/Groups	.toon_backups	01_TOON_Spec_and_Formatting/Healing_Rollback_Register.md
```

---

## 2. Network Endpoints & LLM Evaluation Settings

All CLI tools (`drift_probe_runner.py`, `persona_generator.py`) read `default_base_url` and model identifiers directly from this block—never hardcode IPs inside individual scripts.

```yaml
network_endpoints:
  default_base_url: "http://100.73.178.16:1234/v1"
  default_model: "gemma-4-19b-a4b-it-reap-i1"
  default_auditor_model: "gemma-4-19b-a4b-it-reap-i1"
  request_timeout_sec: 120
  reasoning_retry_token_boost: 512

drift_runner:
  temperature: 0.35
  repetition_penalty: 1.03
  max_tokens: 768
  strict_toon_report: true
```

---

## 3. Canonical Directory & Soft-Group Policy (`v4.5.3`)

```toon
directory_policy[4	]{zone_id	canonical_path	storage_rule	sync_behavior}:
DIR-01	05_Personality_Directory/Personas/<Name>/	Single canonical home per persona (supports optional category subfolders via recursive discovery)	Never moved on disk during group assignment or migration
DIR-02	05_Personality_Directory/Groups/<GroupName>/	Holds only _Group_Template_and_Rules.md, _Group_Asset_Manifest.md, and shared assets/	Auto-syncs <!-- AUTO-SYNC:GROUP-MEMBERS --> table on batch-compile
DIR-03	05_Personality_Directory/00_Master_Persona_Directory.md	Central A-Z phonebook across all Personas/**	Rebuilt automatically by toon_dir_v4.py
DIR-04	05_Personality_Directory/01_Group_Index_and_Roster.md	Central soft-group membership matrix & priority rank index	Rebuilt automatically by toon_dir_v4.py
```

---

## 4. Quick Operations Reference

* **Compile & Sync All Rosters:** `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py batch-compile`
* **Validate Strict TOON v4.4.0:** `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py validate`
* **Soft-Link Persona to Group:** `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py assign-group <Persona> <GroupName>`
* **Start Background Watcher:** `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py watch --background`
