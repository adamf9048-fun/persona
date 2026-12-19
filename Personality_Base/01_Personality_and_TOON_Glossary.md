---
title: "Personality & TOON v4.4 Glossary"
version: "4.2.1"
last_updated: "2026-12-18"
status: "Active"
tags:
  - glossary
  - toon-v4
  - reference
---

# Personality & TOON v4.4 Glossary (`v4.2.1`)

* **Addressable Rule ID (`Persona::Section::RuleID`):** Unique identifier for any tabular row or key-value rule inside `04_Behavioral_and_State_Rules.md` or `05_Inherited_Guardrails.md`, enabling `move-rule` priority reordering and `migrate-rule` cloning.
* **Asset Manifest (`asset_manifest.md` / `_Group_Asset_Manifest.md`):** Auto-synced Markdown inventory tracking primary media/model files (images, LoRAs, meshes, voices, videos), paired sidecars, and a human-editable `Notes` column preserved across scans.
* **Context-Activated Group Compilation:** Compiling a persona with `--group <GroupName>` to produce `<Persona>_Master_Profile_v3__<Group>.md`, injecting Tier 3.5 group rules and inherited group assets without altering the standalone profile.
* **Deterministic Python Pre-Audit:** Automated transcript checks in `drift_probe_runner.py` (`TELEMETRY_LEAK`, `HIGH_TURN_SIMILARITY`, `POSSIBLE_WHOLESALE_REWRITE`, `NUMBER_SEQUENCE_GLITCH`, `PREMATURE_STRESS_TRIGGER`) run prior to LLM Auditor scoring.
* **Domain-Adaptive Probes:** Scenario variants (`creative_writing`, `tactical_strategy`, `epistemic_research`, `systems_architecture`, `general` fallback) selected automatically from each persona's `domain:` frontmatter.
* **In-Place Revision-Safe Write (`write_text_in_place`):** Atomic content overwrite (`path.write_text`) that preserves relative file identity so **Obsidian's native File Recovery** plugin maintains continuous visual snapshot histories.
* **Lexicon Anchors (`lexicon_anchors`):** 4–6 persona-specific vocabulary keywords defined in `01_Identity_and_Embodiment.md` to enforce register separation across personas.
* **Single-Persona Workbench (`[[03_Single_Persona_Workbench]]`):** Interactive vault hub supporting both live auto-populated persona focus (`workbench <Name>`) and static group templates (`workbench --template <Group>`).
* **Stem-Based Sidecar Pairing:** Automatic grouping of auxiliary files (`.json`, `.civitai.info`, `.mtl`, preview `.png`, `.srt`) with their matching primary asset filename stem.
* **TOON v4.4 (Token-Oriented Object Notation):** Tab-delimited tabular Markdown serialization (`header[N\t]{col1\tcol2}:`) designed for minimal token overhead and deterministic parsing.
