---
title: "Personality Base — Vault Control & Navigation Home"
version: "4.1.8"
status: "active"
tags:
  - personality-base
  - toon-v4-4
  - vault-home
---

# Personality Base — Vault Control & Navigation Home

Welcome to the modular **TOON v4.4.0 Personality Engineering & Self-Healing Vault**. All tunable system parameters, network endpoints, model names, and circuit-breaker limits are centralized in **[[00_Vault_Control_Panel]]**.

---

## 1. Core Governance & Architecture Documents

* **[[00_Vault_Control_Panel]]** — Centralized single source of truth for network endpoints (`default_base_url`), model defaults, sampling parameters, and retention/circuit-breaker settings.
* **[[02_Persona_Analytics_Dashboard]]** — Live visual dashboard featuring Mermaid HEXACO charts, archetype quadrant mapping, and cross-persona rule delta comparisons.
* **[[00_Personality_Creation_Playbook_v3]]** — Step-by-step protocol for creating, validating, and stress-testing new modular personas (`v4.0.0`).
* **[[01_Personality_and_TOON_Glossary]]** — Canonical definitions for TOON v4.4, HEXACO vectors, domain-adaptive probes, and self-healing governance terms.
* **[[Self_Healing_Vault_Architecture_Guide]]** — Seven-layer automated self-healing architecture, AI agent contract, and `self_healing_registry`.
* **[[toon_tool_Documentation]]** — CLI reference for `toon_tool.py` + `toon_ops_v4.py` (`v4.1.7`).
* **[[drift_probe_runner_Documentation]]** — CLI reference for `drift_probe_runner.py` (`v4.1.8`).
* **[[Healing_Rollback_Register]]** — Append-only audit log of all automated self-healing backups, rule migrations, and legacy imports.

---

## 2. Live Compiled Personas Dashboard (Obsidian Bases)

![[Index.base]]

---

## 3. Active Persona Roster (Auto-Synced Markdown Links)

<!-- AUTO-SYNC:PERSONA-ROSTER:START -->
* **Aurora** (`creative_writing`) — [[Aurora_Master_Profile_v3]] | [[Aurora_Condensed_v3]] | [[Aurora_Diagnostic_Report_v3]]
* **Kael** (`tactical_strategy`) — [[Kael_Master_Profile_v3]] | [[Kael_Condensed_v3]] | [[Kael_Diagnostic_Report_v3]]
* **Lyra** (`creative_writing`) — [[Lyra_Master_Profile_v3]] | [[Lyra_Condensed_v3]] | [[Lyra_Diagnostic_Report_v3]]
* **Solis** (`epistemic_research`) — [[Solis_Master_Profile_v3]] | [[Solis_Condensed_v3]] | [[Solis_Diagnostic_Report_v3]]
* **Vesper** (`systems_architecture`) — [[Vesper_Master_Profile_v3]] | [[Vesper_Condensed_v3]] | [[Vesper_Diagnostic_Report_v3]]
<!-- AUTO-SYNC:PERSONA-ROSTER:END -->

---

## 4. Quick-Start CLI Cheatsheet (Zero Hardcoded Endpoints)

All commands automatically read `default_base_url`, `default_model`, and `vault_root` from **[[00_Vault_Control_Panel]]**:

```powershell
# 1. Audit governance sync, normalize filenames, repair TOON tables & auto-compile
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py check-governance

# 2. Batch-compile all personas, sync vault indexes & render 02_Persona_Analytics_Dashboard.md
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py batch-compile

# 3. Validate strict TOON v4.4.0 syntax across the entire vault
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py validate

# 4. Run the Domain-Adaptive 5-Probe Diagnostic Batch (reads endpoint & model from 00_Vault_Control_Panel.md)
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py batch-run --reset-cycles

# 5. Run a single persona diagnostic (optional --base-url override supported)
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py run .\04_Personality_Examples\Lyra --reset-cycles

# 6. Inspect, reorder, or migrate addressable rules across personas
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py list-rules Kael
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py move-rule Kael user_social_distraction --to-priority 1
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py migrate-rule Kael user_social_distraction --to Lyra --copy

# 7. Import & upgrade an outdated persona sheet into modern 5-component TOON v4.4 format
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py import-legacy .\path\to\Old_Persona.md

# 8. Roll back the most recent automated edit or clear the last backup snapshot
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py rollback --last
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py scrub-last
```
