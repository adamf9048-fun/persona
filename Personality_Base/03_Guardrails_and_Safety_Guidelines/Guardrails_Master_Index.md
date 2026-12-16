---
title: Guardrails & Safety Guidelines Master Index
type: guardrail_index
version: "3.3.0"
toon_spec_version: "4.4.0"
status: active
target_folder: 03_Guardrails_and_Safety_Guidelines
tags:
  - guardrails
  - safety
  - inheritance
---

# Guardrails & Safety Guidelines Master Index (v3.3.0)
> **Vault Path:** `03_Guardrails_and_Safety_Guidelines/Guardrails_Master_Index.md`  
> **Architecture:** Modular safety, ethical, and anti-drift rules stored as independent Obsidian notes. Personas inherit these blocks via `[[wikilinks]]` inside `components/05_Inherited_Guardrails.md`, which `toon_tool.py` compiles into the final persona schema.

---

## 1. Live Guardrails Database View (Obsidian Bases)
![[Index.base#Guardrails & Safety Modules]]

---

## 2. Modular Guardrail Catalog (Auto-Synced by `toon_tool.py`)
> *Managed automatically between the `AUTO-SYNC` markers whenever `toon_tool.py` compiles or runs `sync-indexes`.*

<!-- AUTO-SYNC:GUARDRAILS-CATALOG:START -->
* [[Core_Ethical_and_Alignment_Rules]]
* [[Domain_Specific_Guardrails]]
* [[Persona_Integrity_and_Anti_Sycophancy]]
<!-- AUTO-SYNC:GUARDRAILS-CATALOG:END -->

---

## 3. How Inheritance Works in `05_Inherited_Guardrails.md`
To attach guardrails to any persona, link the desired module notes in `components/05_Inherited_Guardrails.md`:

```markdown
## Inherited Guardrail Modules
- [[Core_Ethical_and_Alignment_Rules]]
- [[Persona_Integrity_and_Anti_Sycophancy]]
- [[Domain_Specific_Guardrails]]
```
When `toon_tool.py compile` or `batch-compile` runs, it extracts the `guardrails_tier_*` blocks from each linked note, tags them with `# INHERITED FROM: [[Module_Name]]`, and enforces deterministic Tier ordering (`Tier 1 > Tier 2 > Tier 3 > Tier 4`).

---

## Related Vault Documentation
* [[00_Vault_Home]]
* [[00_Personality_Creation_Playbook_v3]]
* [[toon_tool_Documentation]]
