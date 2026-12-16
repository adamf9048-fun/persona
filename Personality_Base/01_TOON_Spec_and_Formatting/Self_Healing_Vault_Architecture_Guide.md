---
title: Self-Healing Vault Architecture & Maintenance Guide
version: 4.1.7
status: active
tags:
  - governance
  - self-healing
  - architecture
  - toon-v4-4
---

# Self-Healing Vault Architecture & Maintenance Guide (`v4.1.7`)

This document defines the automated self-healing layers, AI coding agent guardrails, and machine-readable change triggers that keep `Personality_Base` synchronized across code, modular persona components, Obsidian dashboards, and documentation.

---

## 1. Seven Automated Self-Healing Layers

| Layer | Module / Hook | Trigger Condition | Automated Remediation |
| :--- | :--- | :--- | :--- |
| **1. Folder-Namespace Normalization** | `toon_tool.py` (`normalize_component_filenames`) | Prefixed component file dropped into `components/` (e.g., `Lyra_01_Identity_and_Embodiment.md`) | Backs up original to `.toon_backups/` and renames in-place to `01_Identity_and_Embodiment.md`. |
| **2. Preflight & Stale Build Compilation** | `toon_tool.py` + `drift_probe_runner.py` | Uncompiled persona or `components/*.md` newer than `*_Master_Profile_v3.md` | Prompts `[Y/n]` (or `--auto-compile`) to compile all 5 components and sync indexes. |
| **3. Legacy Sheet Upgrade & Backfill** | `toon_ops_v4.py` (`import-legacy`) | Older monolithic or comma/pipe TOON persona sheet imported | Archives raw file, converts tables to tab-delimited TOON v4.4, backfills `domain`, `lexicon_anchors`, `social_boundary`, and `INT-05`. |
| **4. Versioned Backup & Obsidian File Recovery** | `toon_tool.py` + `toon_ops_v4.py` (`write_text_in_place`) | Any automated edit, rule reorder (`move-rule`), migration (`migrate-rule`), or report overwrite | Archives versioned snapshot to `.toon_backups/<Scope>/vNNN_<timestamp>/`, logs to `[[Healing_Rollback_Register]]`, and writes atomically in-place so Obsidian's native **File Recovery** plugin preserves continuous diff history. |
| **5. Circuit-Breaker Loop Protection** | `toon_tool.py` (`check_and_increment_cycle`) | Repeated automated self-correction or batch diagnostic cycles | Caps consecutive cycles at `max_auto_self_correction_cycles` (`3` in `[[00_Vault_Control_Panel]]`) before pausing for human `[Y/n]` confirmation. |
| **6. Reasoning-Token & Pre-Audit Guard** | `drift_probe_runner.py` (`v3.9.3`) | Reasoning model empty reply, `PRB_05` underscore drift, or `PRB-02` premature trigger | Strips `<|channel>thought` blocks, retries empty replies with `+512` tokens, runs deterministic Python pre-audit (`run_deterministic_preaudit`), and preserves `[SYSTEM_LOG]` telemetry. |
| **7. Live Visual & Index Synchronization** | `toon_tool.py` + `toon_ops_v4.py` (`sync-indexes`, `render-dashboard`) | Any `batch-compile`, `sync-indexes`, or `watch` cycle | Updates `AUTO-SYNC` blocks in `[[00_Vault_Home]]` & `[[Guardrails_Master_Index]]`, and regenerates `[[02_Persona_Analytics_Dashboard]]` (Mermaid charts + Option 3 Hybrid Rule Matrix). |

---

## 2. AI Agent Self-Healing Contract (Copy-Paste Prompt)

Include this contract when instructing any AI coding assistant to modify this vault:

```text
1. Edit ONLY modular source files under 04_Personality_Examples/<Persona>/components/ (never hand-edit compiled *_Master_Profile_v3.md or *_Condensed_v3.md files).
2. Name component files inside components/ WITHOUT persona-name prefixes (01_Identity_and_Embodiment.md .. 05_Inherited_Guardrails.md).
3. Stage documentation updates as pending diffs for user approval by default.
4. Preserve [SYSTEM_LOG: ...] telemetry tags in diagnostic/human_readable mode; strip them only in production end-user display.
5. Whenever modifying toon_tool.py, toon_ops_v4.py, or drift_probe_runner.py, update paired docs listed in self_healing_registry and run `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py check-governance`.
```

---

## 3. Machine-Readable Governance Registry (TOON v4.4)

`toon_tool.py check-governance` parses the `change_triggers` table below to detect timestamp drift between Python modules and paired documentation:

```toon
self_healing_registry:
  schema_version: "4.1.7"
  control_panel: "00_Vault_Control_Panel.md"
  rollback_register: "01_TOON_Spec_and_Formatting/Healing_Rollback_Register.md"
  change_triggers[5	]{trigger_id	watched_code	paired_docs	verification_cmd}:
    toon_spec_upgrade	toon_tool.py, toon_ops_v4.py, drift_probe_runner.py	TOON_v4.4_Spec_Compliance_Guide.md, 01_Personality_and_TOON_Glossary.md	uv run .\01_TOON_Spec_and_Formatting\toon_tool.py validate
    new_model_quirk	drift_probe_runner.py	Persona_Integrity_and_Anti_Sycophancy.md, drift_probe_runner_Documentation.md	uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py batch-run --auto-compile
    new_guardrail_or_yaml	toon_tool.py, toon_ops_v4.py	Guardrails_Master_Index.md, toon_tool_Documentation.md	uv run .\01_TOON_Spec_and_Formatting\toon_tool.py sync-indexes
    rule_migration_or_dashboard	toon_ops_v4.py	02_Persona_Analytics_Dashboard.md, 00_Vault_Home.md, toon_tool_Documentation.md	uv run .\01_TOON_Spec_and_Formatting\toon_tool.py render-dashboard
    new_persona_added	04_Personality_Examples/*/components/*.md	00_Vault_Home.md, 02_Persona_Analytics_Dashboard.md	uv run .\01_TOON_Spec_and_Formatting\toon_tool.py batch-compile
```
