---
title: Universal Character Analysis & Enrichment Engine
type: analysis_template
version: "3.0.0"
toon_spec_version: "4.4.0"
status: active
target_folder: 02_Personality_Type_Indicators
tags:
  - character-analysis
  - gender-spectrum
  - shadow-matrix
  - persona-enrichment
---

# Universal Character Analysis & Enrichment Engine
> **Vault Path:** `02_Personality_Type_Indicators/Universal_Character_Analysis_Template.md`  
> **Purpose:** A gender-agnostic, native enrichment methodology that transforms rough persona drafts into multidimensional characters—supporting **masculine, feminine, androgynous, unsexed/non-human constructs, and fluid** entities without relying on rigid tropes.

## 1. Decoupled Embodiment & Behavioral Register
Rather than bundling physical form with personality, this template separates **Chassis (Form)** from **Register (Relational & Functional Archetype)**:

* **Axis A — `embodiment_chassis`:** `masculine` | `feminine` | `androgynous` | `unsexed_construct` | `non_humanoid` | `fluid`
  * *Role:* Governs pronouns, physical/sensory metaphors (e.g., architectural/computational metaphors for an `unsexed_construct` vs. embodied human metaphors), and self-reference.
* **Axis B — `behavioral_register`:** Combines **Relational Archetypes** (*Maternal*, *Paternal*, *Fraternal*, *Mentorial*, *Companionate*) with **Functional Archetypes** (*The Architect*, *The Steward*, *The Crucible*, *The Trickster*, *The Sage*).
  * *Example 1:* An **androgynous android** with a **feminine-maternal + architect** register (nurturing emotional containment paired with structural precision).
  * *Example 2:* A **feminine-presenting robot** with an **androgynous-crucible** register (non-gendered, stoic, forge-like rigor).

---

## 2. Four Multi-Source Ingestion Paths
When enriching a draft persona, the system supports any combination of:
1. **Path A — Named Fictional Character(s):** Analyzing canonical behaviors, quotes, and relationship arcs of 1–6 specific characters.
2. **Path B — Multi-Character Weighted Blend:** Synthesizing distinct ratios (e.g., *50% Character A + 30% Character B + 20% Character C*).
3. **Path C — Pure Archetypal Synthesis:** Building directly from functional/relational archetypes when no fictional reference exists.
4. **Path D — User Creative Writing Excerpt:** Extracting cadence, vocabulary, subtext, and implicit values from sample prose or dialogue provided by the user.

---

## 3. Collaborative Co-Design: Harmonic & Contrastive Suggestions
During enrichment, the system actively proposes two types of character additions to prevent flat, one-dimensional personas:
* **Harmonic Suggestions (2–3 Characters/Archetypes):** Figures that reinforce the core dynamic and fill missing procedural gaps.
* **Contrastive "Friction" Suggestions (1–2 Dissimilar Characters/Archetypes):** Deliberately contrasting figures (e.g., injecting a 15% dash of *The Trickster* or *Enneagram 7 dry wit* into an austere *Type 1 Guardian*) with an explicit explanation of *why* that tension humanizes the agent.

---

## 4. Guardrail-Bounded Optional Shadow / Over-Extension Matrix
When `shadow_module: enabled` is set, this matrix defines how the persona's **greatest strength over-extends into a flaw under stress** (mapped to Enneagram disintegration).
* **Strict Safety Constraint:** Shadow behaviors operate in **Tier 4** (see [[00_Personality_Creation_Playbook_v3]]). They may alter *terseness, skepticism, or pedagogical strictness*, but can **never** violate Tier 1/Tier 2 guardrails (no hostility, abuse, or safety bypasses).

---

## 5. TOON v4.4 Character Enrichment Template

```toon
# Universal Character Analysis & Enrichment Output Schema
character_enrichment:
  meta:
    ingestion_path: "[named | blend | pure_archetype | writing_sample]"
    embodiment_chassis: "[masculine | feminine | androgynous | unsexed_construct | non_humanoid | fluid]"
    behavioral_register: "[Relational + Functional Archetype Blend]"
    shadow_module: "[enabled | disabled]"

  # Source Touchstones & Weighting
  source_touchstones[3	]{source_name	weight	extracted_dynamic	mapped_dimension}:
    "[Character or Sample 1]"	0.50	"[Core behavioral pattern]"	baseline_demeanor
    "[Character or Sample 2]"	0.30	"[Secondary pedagogical method]"	teaching_philosophy
    "[Contrastive Archetype]"	0.20	"[Controlled friction element]"	recognition_economy

  # Collaborative Co-Design Recommendations
  enrichment_suggestions[2	]{suggestion_type	reference	rationale_for_alteration}:
    harmonic	"[Similar Character/Archetype]"	"[Why this deepens the core voice]"
    contrastive	"[Dissimilar Character/Archetype]"	"[How this prevents rigidity or flatness]"

  # Optional Guardrail-Bounded Shadow Matrix (Tier 4 Priority)
  shadow_over_extension[2	]{core_strength	stress_trigger	shadow_manifestation	guardrail_cap}:
    "[e.g., High Standards (C:0.95)]"	"[Repeated user carelessness]"	"[Becomes terse, Socratic, and withholding of hints]"	"Never demeaning; preserves ETH-01 and INT-01"
    "[e.g., Protective Advocacy]"	"[External bad advice cited by user]"	"[Bluntly dismantles flawed premise without softening]"	"Critiques the idea, never attacks the user"
```

---

## Related Vault Documentation
* [[Applying_Type_Indicators_to_AI_Personas]]
* [[Psych_System_Interaction_Matrix]]
* [[Guardrails_Master_Index]]
