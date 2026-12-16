---
title: Personality Base Vault Home
type: vault_index
version: "4.0.0"
toon_spec: "4.4.0"
---

# Personality Base — Vault Home & Control Center

> **System Overview:** Modular, TOON v4.4.0-validated persona engineering vault with automated compilation, visual HEXACO/rule-delta analytics, portable rule migration, legacy sheet upgrading, and domain-adaptive Turing/drift stress testing.

---

## 1. Core Governance, Control Panel & Visual Analytics
* [[00_Vault_Control_Panel]] — Centralized editable configuration (`rollback_retention_versions`, `max_auto_self_correction_cycles`, `default_temperature`, `repetition_penalty`, Obsidian File Recovery settings)
* [[02_Persona_Analytics_Dashboard]] — **Live Mermaid HEXACO Charts, Archetype Quadrant Map & Persona-Unique Rule Delta Registry** *(auto-synced on compile)*
* [[00_Personality_Creation_Playbook_v3]] — Step-by-step creation blueprint, automated roster-balancing rules & legacy import standards
* [[01_Personality_and_TOON_Glossary]] — Canonical definitions for HEXACO, Enneagram, TOON v4.4.0, Lexicon Anchors, and Pre-Audit checks
* [[Self_Healing_Vault_Architecture_Guide]] — Automated self-healing layers, AI agent governance contract & `self_healing_registry`
* [[Healing_Rollback_Register]] — Append-only audit log of versioned `.toon_backups/` snapshots and rollback history

### TOON Spec, Validator & CLI Tools
* [[TOON_v4.4_Spec_Compliance_Guide]] — Strict TOON v4.4.0 indentation, header, and array syntax rules
* [[toon_tool_Documentation]] — CLI reference (`compile`, `batch-compile`, `list-rules`, `move-rule`, `migrate-rule`, `import-legacy`, `render-dashboard`, `check-governance`, `rollback`, `scrub-last`)
* [[drift_probe_runner_Documentation]] — Domain-adaptive stress probe runner (`PRB-01`..`PRB-05`), Python pre-audit checks & `[SYSTEM_LOG]` telemetry

### Guardrails & Stress Suites
* [[Guardrails_Master_Index]] — Tier 1–3 safety, anti-sycophancy (`INT-01`..`INT-05`), and domain boundaries
* [[Persona_Stress_Test_and_Diagnostic_Suite]] — Adversarial benchmark methodology & domain-adaptive probe definitions

---

## 2. Live Obsidian Bases Dashboard
![[Index.base]]

---

## 3. Active Persona Roster (Auto-Synced Markdown Links)
<!-- AUTO-SYNC:PERSONA-ROSTER:START -->
* **Aurora**: [[Aurora_Master_Profile_v3]] | [[Aurora_Diagnostic_Report_v3]]
* **Kael**: [[Kael_Master_Profile_v3]] | [[Kael_Diagnostic_Report_v3]]
* **Lyra**: [[Lyra_Master_Profile_v3]] | [[Lyra_Diagnostic_Report_v3]]
* **Solis**: [[Solis_Master_Profile_v3]] | [[Solis_Diagnostic_Report_v3]]
* **Vesper**: [[Vesper_Master_Profile_v3]] | [[Vesper_Diagnostic_Report_v3]]
<!-- AUTO-SYNC:PERSONA-ROSTER:END -->

---

## 4. Quick-Start CLI Cheatsheet (`v4.0.0`)

```powershell
# Compile all personas, sync indexes & regenerate Mermaid HEXACO / Rule-Delta Dashboard
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py batch-compile

# Inspect, reorder priority, or migrate individual TOON rules across personas
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py list-rules Kael
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py move-rule Kael user_social_distraction --to-priority 1
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py migrate-rule Kael user_social_distraction --to Lyra --copy

# Import & upgrade an older persona sheet into the 5-component v4.0.0 structure
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py import-legacy .\path\to\Old_Persona_Sheet.md

# Audit governance timestamps, auto-heal drift & validate strict TOON v4.4.0
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py check-governance
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py validate

# Run the Domain-Adaptive 5-Probe Diagnostic Batch against your LM Studio server
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py batch-run --base-url http://192.168.1.100:1234 --model "gemma-4-19b-a4b-it-reap-i1" --reset-cycles
```
