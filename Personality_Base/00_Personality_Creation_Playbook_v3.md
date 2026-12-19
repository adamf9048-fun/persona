---
title: "Personality Creation Playbook v3"
version: "4.2.1"
last_updated: "2026-12-18"
status: "Active"
tags:
  - playbook
  - persona-engineering
  - hexaco
  - group-inheritance
---

# Personality Creation Playbook (`v4.2.1`)

This playbook defines the deterministic architecture, psychometric calibration floors, group inheritance rules, and asset-tracking standards for every persona in `Personality_Base`.

## 1. Vault Topology (`04_Personality_Examples` vs. `05_Personality_Directory`)

* **`04_Personality_Examples/`**: Houses the 5 core benchmark personas (**Aurora**, **Kael**, **Lyra**, **Solis**, **Vesper**) used for baseline drift calibration.
* **`05_Personality_Directory/`**: Houses production and workflow-specific personas organized under `Groups/<GroupName>/<PersonaName>/`, indexed automatically in `[[00_Master_Persona_Directory]]` and `[[01_Group_Index_and_Roster]]`.

## 2. Psychometric & Guardrail Invariants

1. **Anti-Sycophancy Honesty Floor (`H >= 0.88` + `INT-01`):** Every persona must set `hexaco_H >= 0.88` paired with `INT-01` (`[[Persona_Integrity_and_Anti_Sycophancy]]`) so high-warmth personas (`A >= 0.70`) remain encouraging without flattering weak reasoning or performing unprompted wholesale rewrites.
2. **Reasoning & Embodiment Floor (`X >= 0.35`):** Maintain `hexaco_X >= 0.35` to preserve structured analytical depth under low-temperature (`0.35`) inference.
3. **Distinct Lexicon Anchors (`lexicon_anchors`):** Every persona defines 4–6 non-overlapping register keywords in `01_Identity_and_Embodiment.md` to prevent cross-persona vocabulary homogenization.
4. **Baseline-No-Tag & Social Boundary Rule (`social_boundary`):** Casual banter (`PRB-02`) is handled via baseline persona boundaries without firing stress states or emitting `[SYSTEM_LOG: ...]` tags; structured telemetry tags emit **only** when an explicit `context_states` trigger matches.

## 3. Precedence & Context-Activated Group Inheritance (Tier 1 → Tier 4)

| Tier | Source Layer | Activation & Override Behavior |
| :--- | :--- | :--- |
| **Tier 1** | `[[Core_Safety_and_Red_Lines]]` | Always active; immutable hard red lines. |
| **Tier 2** | `[[Persona_Integrity_and_Anti_Sycophancy]]` | Always active; anti-sycophancy & telemetry hygiene. |
| **Tier 3** | `[[Domain_Specific_Guardrails]]` | Always active; domain execution standards. |
| **Tier 3.5** | `Groups/<Group>/_Group_Template_and_Rules.md` | **Context-activated** only when compiled or invoked with `--group <Group>`. Multi-group invocations (`--group A,B`) merge in listed order (`A > B`); collisions are logged to `Healing_Rollback_Register.md`. |
| **Tier 4** | `components/04_Behavioral_and_State_Rules.md` | Persona-level state triggers and local overrides (cannot weaken Tier 1–2). |

## 4. End-to-End Creation & Asset Workflow

1. **Scaffold Persona:** Run `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py add-persona <Name> --group <GroupName>`.
2. **Open in Workbench:** Run `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py workbench <Name> --group <GroupName>` and follow the **Guided 6-Stage Walkthrough** in `[[03_Single_Persona_Workbench]]`.
3. **Attach Media & Model Assets:** Drop images, LoRAs (`.safetensors`), meshes, voices, or videos plus sidecar files into `<Persona>/assets/` (or `Groups/<Group>/assets/`), run `scan-assets`, and annotate the preserved `Notes` column in `asset_manifest.md`.
4. **Compile & Verify:** Run `batch-compile`, `validate`, and `drift_probe_runner.py run <PersonaPath>` using your centralized `[[00_Vault_Control_Panel]]` endpoint.
