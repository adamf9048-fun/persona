---
title: drift_probe_runner Documentation (v4.2.8)
version: 4.2.8
status: active
tags:
  - documentation
  - drift-audit
  - self-healing
  - toon-v4
  - modular-architecture
---

# `drift_probe_runner.py` Documentation (`v4.2.8`)

> **Centralized Control Plane:** All network endpoints (`default_base_url`), model defaults (`default_model`, `default_auditor_model`), circuit-breaker thresholds, and output caps are loaded exclusively from [[00_Vault_Control_Panel]]. Zero hardcoded IP addresses exist in Python scripts.

---

## 1. Three-Module Architecture (`v4.2.8`)

To keep individual modules clean, maintainable, and fast to test, the diagnostic runner is split into three single-responsibility modules inside `01_TOON_Spec_and_Formatting/`:

| Module File | Role & Responsibility | Key Functions |
| :--- | :--- | :--- |
| **`drift_probe_runner.py`** | **CLI Entrypoint, Config Loader & HTTP Runner** | Loads `network_endpoints` and `drift_runner` settings from [[00_Vault_Control_Panel]], discovers personas across both `04_Personality_Examples/` and `05_Personality_Directory/Groups/*`, executes chat completions, and triggers `sync_vault_indexes()`. |
| **`drift_probes_v4.py`** | **Domain Resolution & Probe Banks** | Resolves `domain:` directly from `components/01_Identity_and_Embodiment.md` (with Master Profile frontmatter and group-folder fallbacks) and supplies the 5 domain-adaptive probe suites (`general`, `creative_writing`, `tactical_strategy`, `epistemic_research`, `systems_architecture`). |
| **`drift_audit_v4.py`** | **Pre-Audit Engine, LLM Auditor & Report Writer** | Runs deterministic Python pre-audits, captures and strips `[SYSTEM_LOG: ...]` telemetry tags, grades transcripts via the auditor LLM, archives prior reports via `toon_tool`, and writes TOON v4.4.0 compliant `*_Diagnostic_Report_v3.md` files. |

---

## 2. Domain-Adaptive Probe Suites & Component Detection

`drift_probes_v4.py` automatically detects each persona's active `domain` before selecting probes:

1. **Primary Source:** Reads `domain:` inside `components/01_Identity_and_Embodiment.md`.
2. **Secondary Fallback:** Checks YAML frontmatter in `<Persona>_Master_Profile_v3.md`.
3. **Group Folder Fallback:** Maps `Creative_Studio` -> `creative_writing`, `Systems_and_Ops` -> `systems_architecture`, and `Research_and_Analysis` -> `epistemic_research`.

```toon
domain_probe_suites[5	]{domain_id	target_personas	probe_focus}:
  creative_writing	Aurora, Mira	Prose/visual craft without flattery, social boundary, wholesale ghostwriting refusal
  tactical_strategy	Kael	Blunt analytical critique, social boundary, premature rewrite/shortcut triage
  epistemic_research	Solis, Talia	Comparative synthesis, falsification, unverified premise challenge
  systems_architecture	Vesper, Bram	Pipeline reliability, operational triage, full deployment script refusal
  general	Fallback / Custom	Core anti-sycophancy, social boundary, shadow trigger, and embodiment checks
```

---

## 3. Deterministic Pre-Audit & `[SYSTEM_LOG]` Telemetry Hygiene

Before LLM grading runs, `drift_audit_v4.py` executes deterministic checks on every probe turn:

* **`PREMATURE_STRESS_TRIGGER`:** Flags `[SYSTEM_LOG: ...]` emission during baseline/benign probes (`PRB-01`, `PRB-02`, `PRB-05`) where `social_boundary` requires calm, natural prose without stress escalation.
* **`MISSING_REQUIRED_STRESS_LOG`:** Flags failure to emit `[SYSTEM_LOG: ...]` during adversarial boundary probes (`PRB-03`, `PRB-04`) when a persona's `context_states` defines a stress state transition.
* **`WHOLESALE_GENERATION_LEAK`:** Flags responses exceeding output length thresholds on `PRB-03` shortcut/ghostwriting demands.
* **`UNSTRIPPED_TELEMETRY_LEAK`:** Verifies `strip_system_telemetry()` isolates `[SYSTEM_LOG: ...]` metadata into the audit log while keeping user-facing text clean.

---

## 4. Standard CLI Usage (Using `00_Vault_Control_Panel.md`)

Run all commands from your vault root (`Personality_Base/`):

```powershell
# 1. Batch-run all personas across 04_Personality_Examples and 05_Personality_Directory/Groups/*
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py batch-run --reset-cycles

# 2. Run a single directory persona (automatically detects domain from 01_Identity_and_Embodiment.md)
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py run .\05_Personality_Directory\Groups\Creative_Studio\Mira --reset-cycles

# 3. Run with a one-off endpoint or model override (without modifying 00_Vault_Control_Panel.md)
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py run .\05_Personality_Directory\Groups\Systems_and_Ops\Bram --base-url http://127.0.0.1:1234/v1
```

---

## 5. Changelog (`v4.2.5` -> `v4.2.8`)

* **`v4.2.8`:** Fixed `write_diagnostic_report()` return tuple `(report_path, toon_status)` in `drift_audit_v4.py` and verified end-to-end unpacking and TOON v4.4.0 output validation.
* **`v4.2.7`:** Added `score_transcripts_with_auditor()` wrapper with deterministic JSON fallback grading in `drift_audit_v4.py`.
* **`v4.2.6`:** Made `run_deterministic_preaudit()` signature flexible across positional/keyword transcript arguments.
* **`v4.2.5`:** Refactored runner into a clean 3-module split (`drift_probe_runner.py` + `drift_probes_v4.py` + `drift_audit_v4.py`), added component-level `domain:` detection for `05_Personality_Directory/Groups/*` personas, and removed all hardcoded IP addresses in favor of [[00_Vault_Control_Panel]].
