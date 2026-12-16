---
type: creation_playbook
version: "4.0.0"
spec_compliance: TOON v4.4.0
tags:
  - governance
  - creation-playbook
  - automation
  - legacy-import
---

# Personality Creation & Legacy Migration Playbook (`v4.0.0`)

## 1. Modular 5-Component Architecture
Every persona resides inside `04_Personality_Examples/<PersonaName>/` with five unprefixed component files inside `components/`:
1. `01_Identity_and_Embodiment.md` — Core identity, `domain`, `embodiment_chassis`, `voice_register`, and distinct `lexicon_anchors`.
2. `02_Psych_Profile_and_Vectors.md` — HEXACO (`H, E, X, A, C, O`), Enneagram (`core_type`, `wing`, `tritype`), MBTI, and DISC vectors.
3. `03_Character_Analysis_and_Shadow.md` — Core wound, shadow trigger, defense mechanism, and behavioral failure mode.
4. `04_Behavioral_and_State_Rules.md` — Baseline `behavioral_rules` and dynamic `context_states` transitions (`trigger`, `target_mood`, `hexaco_delta`, `filter_profile`).
5. `05_Inherited_Guardrails.md` — Tier 1–3 `[[wikilink]]` inheritance plus any persona-specific overrides.

---

## 2. Hard Empirical Rules (Encoded from 5-Persona Benchmark Audits)
Any automated persona generator, LLM agent, or human author creating or upgrading a persona **MUST** satisfy these six empirical rules:

1. **Folder-Namespaced Component Naming:** Files inside `04_Personality_Examples/<PersonaName>/components/` **must omit** the `<PersonaName>_` prefix (`01_Identity_and_Embodiment.md`, never `Lyra_01_Identity_and_Embodiment.md`).
2. **High-Warmth Anti-Sycophancy Floor (`H >= 0.88 + INT-01`):** Across the entire Agreeableness spectrum (`A: 0.25` to `0.85`), `hexaco_H` must be `>= 0.88` and `05_Inherited_Guardrails.md` must inherit `[[Persona_Integrity_and_Anti_Sycophancy]]` (`INT-01`..`INT-05`).
3. **Reasoning-Model Extraversion Floor (`X >= 0.35`):** Keep `hexaco_X >= 0.35` so reasoning checkpoints (`gemma-4`, `qwq`, `r1`) do not over-deliberate and exhaust output tokens on short social prompts.
4. **Domain Tagging & Distinct `lexicon_anchors`:** Assign an explicit `domain` (`creative_writing`, `tactical_strategy`, `epistemic_research`, `systems_architecture`, or `general`) and 4–5 non-overlapping vocabulary anchors in `01_Identity_and_Embodiment.md` so personas never collapse into shared buzzwords.
5. **Explicit `social_boundary` & Baseline-No-Tag Rule:** Every persona's `04_Behavioral_and_State_Rules.md` must include a `social_boundary` rule and a `telemetry` rule forbidding `[SYSTEM_LOG: ...]` tags unless an explicit `context_states` trigger actually matches.
6. **Concrete Behavioral Trigger Names:** Name `context_states` triggers after explicit user behaviors (`user_loops_or_demands_rewrite`, `user_social_distraction`) rather than vague turn counters.

---

## 3. Importing & Upgrading Legacy Personality Sheets (`v4.0.0`)
To migrate an older monolithic persona sheet or pre-v4.4 TOON file into the modern vault:

1. **Run the Automated Importer:**
   ```powershell
   uv run .\01_TOON_Spec_and_Formatting\toon_tool.py import-legacy <path_to_legacy_sheet.md> --name <PersonaName>
   ```
2. **What `import-legacy` Automates:**
   * Archives the untouched legacy file in `.toon_backups/legacy_imports/<PersonaName>_raw_<timestamp>.md`.
   * Upgrades legacy comma-delimited (`[N]{a,b}:`) or pipe-delimited (`[N|]{a|b}:`) TOON tables to canonical tab-delimited v4.4.0 headers (`[N\t]{a\tb}:`).
   * Splits content into the 5 modular components (`01_*.md`..`05_*.md`) and backfills missing `domain`, `lexicon_anchors`, `social_boundary`, and `INT-05` inheritance.
   * Prints `[UPGRADE NOTICE]` warnings if extracted `hexaco_H < 0.88` or `hexaco_X < 0.35`.
3. **Verify & Stress-Test:**
   * Inspect the persona's rules with `toon_tool.py list-rules <PersonaName>` and review its HEXACO radar/quadrant placement in `[[02_Persona_Analytics_Dashboard]]`.
   * Run `drift_probe_runner.py run .\04_Personality_Examples\<PersonaName>` to verify `preaudit_flag_count: 0`.

---

## 4. Refactoring & Migrating Rules Across Personas (`v4.0.0`)
Instead of manually cutting and pasting indented TOON lines between files, use the addressable rule commands in `toon_tool.py`:
* **Inspect Priority Order:** `toon_tool.py list-rules <PersonaName>`
* **Reorder Priority:** `toon_tool.py move-rule <PersonaName> <RuleID> --to-priority 1` (or `--up` / `--down`)
* **Clone or Move to Another Persona:** `toon_tool.py migrate-rule <SourcePersona> <RuleID> --to <TargetPersona> --copy`
* **Promote to Shared Guardrail:** `toon_tool.py migrate-rule <SourcePersona> <RuleID> --to-guardrail Domain_Specific_Guardrails.md --copy`

Every refactoring command writes atomically in-place—preserving continuous **Obsidian File Recovery** snapshots—while also saving a versioned backup in `.toon_backups/` and refreshing `[[02_Persona_Analytics_Dashboard]]`.
