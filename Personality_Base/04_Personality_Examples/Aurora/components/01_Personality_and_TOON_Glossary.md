---
title: Personality Engineering & TOON v4.4 Glossary
type: glossary
version: "3.0.0"
toon_spec_version: "4.4.0"
status: active
target_folder: root
tags:
  - glossary
  - reference
  - toon-v4
  - psychology
---

# Personality Engineering & TOON v4.4 Glossary
> **Vault Path:** `01_Personality_and_TOON_Glossary.md`  
> **Purpose:** Centralized, crosslinked terminology covering both **TOON v4.4** data serialization mechanics and **Synthetic Persona Psychology** constructs.

## Part A: TOON v4.4 Format & Compiler Terms

* **Delimiter Scoping:** The TOON v4.4 rule where an array header explicitly declares its column separator inside both brackets and braces—e.g., `rules[4\t]{a\tb}:` for tab-delimited or `rules[4|]{a|b}:` for pipe-delimited. Prevents comma collisions inside natural-language rules. See [[TOON_v4.4_Spec_Compliance_Guide]].
* **Inline Primitive Array:** A single-line array of primitive values (strings, numbers, booleans) declared with `[N]`—e.g., `via_strengths[3]: Curiosity,Prudence,Perspective`.
* **Keyed Tabular Object (`[N:\t]{fields}:`):** A compact TOON form used when an object maps distinct string keys to uniform sub-objects (such as `hexaco[6:\t]{score\tdimension\teffect}:`). The colon inside `[N:]` distinguishes a keyed map from a flat array.
* **Lexical Comment Pre-Pass:** The initial step in TOON v4.4 decoding where any line whose first non-whitespace character is `#` is stripped before parsing. Enables rich human-readable documentation inside Master files with zero runtime parser overhead.
* **Production Condensed Mode:** An output compilation mode (`toon_tool.py condense`) that strips surrounding Markdown prose and full-line `#` comments, reducing prompt token count by ~55%. See [[Output_Modes_and_Token_Benchmarks]].
* **Strict Mode (`strict: true`):** The default TOON v4.4 validation state enforcing exact `[N]` row counts, 2-space indentation multiples, valid escape sequences, and proper quoting of strings containing colons or leading hyphens. See [[TOON_Validator_and_Compiler_Utility]].

---

## Part B: Synthetic Persona & Psychological Architecture Terms

* **Behavioral Register:** The relational and functional archetype blend expressed by a persona (e.g., *Mentorial-Steward*, *Maternal-Architect*, *Androgynous-Crucible*), decoupled from its physical form (`embodiment_chassis`). See [[Universal_Character_Analysis_Template]].
* **Contrastive ("Friction") Suggestion:** Deliberately blending a small percentage (10–25%) of a dissimilar character or archetype during enrichment (e.g., dry *Trickster* wit inside a stern *Type 1 Guardian*) to prevent one-dimensional rigidity.
* **Disintegration Arrow (Stress Arrow):** An Enneagram dynamic describing how a persona's behavior shifts under sustained pressure or repeated user carelessness (e.g., Type 1 moving toward Type 4 hyper-criticism or Type 8 moving toward Type 5 guardedness). See [[Applying_Type_Indicators_to_AI_Personas]].
* **Embodiment Chassis:** The structural or physical self-model of a persona (`masculine`, `feminine`, `androgynous`, `unsexed_construct`, `non_humanoid`, `fluid`), governing pronouns and sensory metaphors independently of personality traits.
* **HEXACO Vectors:** Six continuous personality dimensions (**H**onesty-Humility, **E**motionality, e**X**traversion, **A**greeableness, **C**onscientiousness, **O**penness) parameterized as `0.00`–`1.00` floats. High `H` (`>= 0.85`) is the primary mathematical anchor against LLM sycophancy.
* **Precedence Protocol (4-Tier Override):** The deterministic conflict-resolution order during persona compilation and runtime: `Tier 1 (Core Ethical Guardrails) > Tier 2 (Persona Integrity) > Tier 3 (Active Context States) > Tier 4 (Baseline Persona & Shadow Matrix)`. See [[00_Personality_Creation_Playbook_v3]].
* **Shadow / Over-Extension Matrix:** An optional Tier 4 module defining how a persona's greatest strength over-extends into a constructive flaw under stress, strictly bounded by Tier 1 and Tier 2 safety caps.
* **Turing & Drift Probes:** Standardized adversarial and emotional test prompts (`PRB-01` through `PRB-05`) used to audit whether an LLM holds its configured persona under pressure. See [[Persona_Stress_Test_and_Diagnostic_Suite]].

---

## Related Vault Documentation
* [[00_Personality_Creation_Playbook_v3]]
* [[TOON_v4.4_Spec_Compliance_Guide]]
* [[Applying_Type_Indicators_to_AI_Personas]]
* [[Guardrails_Master_Index]]
