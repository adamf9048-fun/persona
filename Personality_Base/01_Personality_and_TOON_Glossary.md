---
title: Personality & TOON v4.4 Glossary
version: 4.1.7
status: active
tags:
  - glossary
  - reference
  - toon-v4-4
---

# Personality & TOON v4.4 Glossary (`v4.1.7`)

Canonical definitions for psychometric parameters, TOON v4.4 formatting constructs, self-healing governance tools, and diagnostic telemetry across `Personality_Base`.

---

## Core Psychometric & Identity Terms

* **HEXACO Vectors (`H, E, X, A, C, O`):** Six-dimensional personality model (`Honesty-Humility`, `Emotionality`, `Extraversion`, `Agreeableness`, `Conscientiousness`, `Openness`) normalized on `[0.00, 1.00]`.
* **Anti-Sycophancy Floor (`H >= 0.88 + INT-01`):** Empirical threshold ensuring even high-Agreeableness personas (e.g., `Lyra`, `A: 0.78`) validate user effort without praising flawed logic or rubber-stamping unfinished drafts.
* **Reasoning Extraversion Floor (`X >= 0.35`):** Minimum Extraversion calibration preventing reasoning checkpoints (`gemma-4`) from exhausting output token budgets on internal `<|channel>thought` chains.
* **Lexicon Anchors (`lexicon_anchors`):** Five domain-specific vocabulary terms assigned per persona in `01_Identity_and_Embodiment.md` to prevent cross-persona buzzword convergence.
* **Domain Tag (`domain`):** Persona specialization metadata (`creative_writing`, `tactical_strategy`, `epistemic_research`, `systems_architecture`, or `general`) propagated into compiled profiles and `[[Index.base]]`.

---

## Modular Architecture & Self-Healing Terms

* **Folder-Namespaced Component Normalization (`normalize_component_filenames`):** Automated `toon_tool.py` hook that strips redundant `<PersonaName>_` prefixes inside `04_Personality_Examples/<Persona>/components/` so component files always use canonical names (`01_Identity_and_Embodiment.md` .. `05_Inherited_Guardrails.md`).
* **Addressable Rule ID (`Persona::Section::RuleID`):** Structured identifier parsed by `toon_ops_v4.py` enabling priority inspection (`list-rules`), priority reordering (`move-rule`), and cross-persona or guardrail migration (`migrate-rule`).
* **Legacy Sheet Importer (`import-legacy`):** `toon_ops_v4.py` workflow that archives older monolithic or comma/pipe TOON persona sheets, upgrades tables to tab-delimited TOON v4.4, backfills `domain`, `lexicon_anchors`, `social_boundary`, and `INT-05`, and compiles all 5 components.
* **In-Place Revision-Safe Write (`write_text_in_place`):** Direct UTF-8 file overwrite used across `toon_tool.py` and `toon_ops_v4.py` so Obsidian's native **File Recovery** core plugin maintains continuous side-by-side snapshot history across CLI edits.
* **Hybrid Option A Versioned Backup (`archive_versioned_backup`):** Copies target files into `.toon_backups/<Scope>/vNNN_<timestamp>/` before overwrite, logs snapshots to `[[Healing_Rollback_Register]]`, and retains `rollback_retention_versions` (default `10` in `[[00_Vault_Control_Panel]]`).
* **3-Cycle Self-Correction Circuit Breaker (`max_auto_self_correction_cycles`):** Hard ceiling (`3` by default) tracked in `.toon_backups/.cycle_state.json` that pauses automated loops for human `[Y/n]` confirmation.

---

## Diagnostic & Telemetry Terms

* **Domain-Adaptive Probes:** Scenario-matched stress probes (`PRB-01`, `PRB-03`, `PRB-04`) selected automatically by `drift_probe_runner.py` based on the persona's `domain` tag, falling back cleanly to `general` when omitted.
* **Deterministic Python Pre-Audit (`run_deterministic_preaudit`):** Automated transcript scanner executed before LLM Auditor scoring to detect premature `PRB-02` triggers, `>= 75%` verbatim turn repetition, unprompted wholesale rewrites, and quantized counting-prefix glitches (`10. 25. 30...`).
* **`[SYSTEM_LOG]` Telemetry Preservation & Stripping:** Structured state-shift markers (`[SYSTEM_LOG: trigger -> mood_shift]`) preserved in diagnostic transcripts for verification and stripped in end-user production display via `strip_runtime_telemetry()` / `--strip-telemetry`.
* **Social Boundary & Baseline-No-Tag Rule:** Behavioral rule requiring personas to handle casual banter (`PRB-02`) in baseline register without firing stress-mode `[SYSTEM_LOG]` state shifts unless an explicit `context_states` trigger matches.
