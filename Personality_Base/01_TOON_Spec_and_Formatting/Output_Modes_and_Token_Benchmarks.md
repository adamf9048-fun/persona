---
title: Output Modes & Token Efficiency Benchmarks
type: reference_guide
version: "3.0.0"
toon_spec_version: "4.4.0"
status: active
target_folder: 01_TOON_Spec_&_Formatting
tags:
  - token-efficiency
  - benchmarks
  - output-modes
---

# Output Modes & Token Efficiency Benchmarks
> **Vault Path:** `01_TOON_Spec_&_Formatting/Output_Modes_and_Token_Benchmarks.md`  
> **Core Principle:** By default, the v3.0 system generates **Human-Readable Master Output** (prioritizing auditability, Obsidian backlinking, and commented psychological metrics). **Condensed Production Output** is generated on demand when minimizing context-window footprint.

## 1. Comparison of the Three Vault Output Modes

| Output Mode | Wrapper & Comments | Approx. Size | Approx. Tokens | Primary Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **1. Modular Components** (`components/*.md`) | Full Markdown + YAML + `#` comments | ~14–18 KB total | ~3,500–4,500 | Version-controlled editing, inheritance tracking, and Obsidian graph exploration. |
| **2. Human-Readable Master** (`*_Master_Profile_v3.md`) | Single Markdown file + commented TOON v4.4 | ~11–13 KB | ~2,800–3,200 | **Default Playbook Output.** Ideal for human review, LLM studio testing, and prompt debugging. |
| **3. Condensed Production** (`*_Production_Condensed_v3.md`) | Pure TOON v4.4 (`#` comments & prose stripped) | ~4.5–5.8 KB | ~1,150–1,450 | Live API/local LLM system prompts where every token counts (~55% token savings vs. Master). |

---

## 2. Section-by-Section Format & Token Efficiency Rules
Based on cross-section analysis of TOON v4.4 encodings:

1. **Psychological Vectors (`hexaco[6:\t]`):** Use **Keyed Tabular** syntax. Encoding 6 dimensions with numerical scores and behavioral anchors takes ~110 tokens (vs. ~280 tokens in prose paragraphs).
2. **Guardrails & Behavioral Rules (`[N\t]{fields}:`):** Use **Grouped Tab-Delimited Tables**. Grouping by category or tier eliminates repeated keys and avoids quote-escaping commas inside rule descriptions (~45–60% smaller than JSON).
3. **Dynamic Context States (`context_states[N\t]`):** Use **Flat Tabular** syntax so the LLM can scan trigger conditions and `hexaco_delta` shifts in a single pass.
4. **Response Patterns & Archetypal Nuance:** Use **Light 2-Space Hierarchy** (`response_patterns:`) because individual situations contain non-uniform sub-attributes (structure arrays, tone shifts, example phrases).

---

## 3. How to Switch Modes
* **In Conversation:** State `"Output in Production Condensed mode"` to suppress Markdown commentary and `#` lines. Otherwise, the system always outputs **Human-Readable Master** format.
* **Via CLI Compiler:** Run `uv run toon_tool.py condense <Master_File.md> -o <Prod_File.toon>` (see [[TOON_Validator_and_Compiler_Utility]]).

---

## Related Vault Documentation
* [[TOON_v4.4_Spec_Compliance_Guide]]
* [[TOON_Validator_and_Compiler_Utility]]
* [[01_Personality_and_TOON_Glossary]]
