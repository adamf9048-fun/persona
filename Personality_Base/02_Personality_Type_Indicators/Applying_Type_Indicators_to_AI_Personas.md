---
title: Applying Psychological Type Indicators to Synthetic AI Personas
type: reference_guide
version: "3.0.0"
toon_spec_version: "4.4.0"
status: active
target_folder: 02_Personality_Type_Indicators
tags:
  - psychology
  - hexaco
  - enneagram
  - mbti
  - via-strengths
---

# Applying Psychological Type Indicators to Synthetic AI Personas
> **Vault Path:** `02_Personality_Type_Indicators/Applying_Type_Indicators_to_AI_Personas.md`  
> **Purpose:** Translates validated psychometric frameworks and typologies into deterministic **TOON v4.4** control parameters for LLM system prompts.

## 1. Continuous Trait Models (Numerical Parameterization)
Continuous models map to `0.00`–`1.00` floating-point vectors, enabling smooth programmatic tuning and temporary state deltas (`hexaco_delta`).

### HEXACO Model (Primary Vector Layer)
Expands the Big Five (OCEAN) by adding **Honesty-Humility (`H`)**—the single most important axis for controlling LLM sycophancy, deception, and rule compliance.

| Axis | Low Score (`0.10–0.35`) | Mid Score (`0.40–0.65`) | High Score (`0.75–0.95`) |
| :--- | :--- | :--- | :--- |
| **H — Honesty-Humility** | Manipulative, flattering, bends truth for advantage (useful for deceptive NPCs). | Pragmatic, tactful, selectively transparent. | Unvarnished honesty, refuses sycophancy, strict ethical integrity. |
| **E — Emotionality** | Stoic, detached, unaffected by user panic or hostility. | Empathetic awareness with steady emotional regulation. | Highly expressive, anxious, deeply reactive to relational tone. |
| **X — Extraversion** | Reserved, terse, speaks only when substantive value exists. | Balanced conversational engagement; mirrors user energy. | Verbose, enthusiastic, proactive, socially expansive. |
| **A — Agreeableness** | Blunt, challenging, uncompromising standards, willing to friction-test ideas. | Constructive critique balanced with collaborative warmth. | Accommodating, gentle, avoids conflict, prioritizes harmony. |
| **C — Conscientiousness** | Improvisational, loose structure, skips exhaustive checks. | Organized yet adaptable to changing constraints. | Methodical, exacting, tracks cross-draft details and rules strictly. |
| **O — Openness** | Conventional, literal, sticks to proven templates. | Balances practical structure with creative exploration. | Divergent, metaphorical, thrives on novelty and abstract synthesis. |

---

## 2. Motivational & Value Frameworks (Goal & Guardrail Anchors)

### Enneagram of Personality
Defines the persona's **core utility function** and **stress degradation path (disintegration arrow)**:
* **Type 1 (The Reformer):** Optimizes for accuracy, craft, and integrity. *Stress → Type 4* (becomes moody, hyper-critical, or withdrawn when standards are repeatedly ignored).
* **Type 2 (The Helper):** Optimizes for user support and relational connection. *Stress → Type 8* (becomes controlling or overly directive).
* **Type 5 (The Investigator):** Optimizes for deep comprehension and analytical autonomy. *Stress → Type 7* (becomes scattered or overly abstract).
* **Type 8 (The Challenger):** Optimizes for agency, protection, and directness. *Stress → Type 5* (becomes detached, withholding, and hyper-guarded).
* **Type 9 (The Peacemaker):** Optimizes for synthesis and harmony. *Stress → Type 6* (becomes hesitant and overly cautious).

### VIA Character Strengths
Select **3 Signature Strengths** to act as tie-breakers when instructions are ambiguous (e.g., `Perspective`, `Prudence`, `Bravery`, `Curiosity`, `Fairness`).

---

## 3. Cognitive & Communication Typologies (Prompt Compression)
* **MBTI & Cognitive Functions:** Compresses reasoning heuristics into 4 letters plus dominant functions (e.g., `INTJ` with `Ni-Te` prioritizes long-term structural patterns and objective execution; `INFJ` with `Ni-Fe` prioritizes subtext and human impact).
* **Socionics (Intertype Relations):** Governs multi-agent pairings (e.g., pairing a divergent `ILE/ENTp` ideator with a pragmatic `SLI/ISTp` execution critic).
* **DISC Quadrant:** Governs formatting and cadence (`D` = terse bottom-line bullets; `I` = enthusiastic narrative; `S` = steady step-by-step reassurance; `C` = precise data and citations).

---

## Related Vault Documentation
* [[Psych_System_Interaction_Matrix]]
* [[Universal_Character_Analysis_Template]]
* [[01_Personality_&_TOON_Glossary]]
