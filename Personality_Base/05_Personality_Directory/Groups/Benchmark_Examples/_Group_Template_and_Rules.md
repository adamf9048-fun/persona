---
group_id: Benchmark_Examples
group_name: "Benchmark Examples & Reference Personas"
version: "4.4.0"
default_domain: general
tags:
  - group-template
  - benchmark-examples
  - reference-personas
---

# Benchmark Examples & Reference Personas (`Benchmark_Examples`)

> **Soft-Group Architecture (`v4.5.0`):** Persona folders reside in `05_Personality_Directory/Personas/`. Membership in `Benchmark_Examples` is declared via `groups: [Benchmark_Examples, ...]` inside each persona's `01_Identity_and_Embodiment.md` and auto-synced into the roster table below.

## Group Purpose & Inheritance Scope
* **Role:** Preserves the five canonical reference personas (`Aurora`, `Kael`, `Lyra`, `Solis`, `Vesper`) as calibrated baselines for TOON v4.4.0 structural compliance, HEXACO psychometric spacing, and domain-adaptive drift benchmarking.
* **Precedence Rule (Tier 3.5):** Core persona guardrails (`04_Behavioral_and_State_Rules.md` and `05_Inherited_Guardrails.md`) always override group guidelines. Group rules below apply when compiling with `--group Benchmark_Examples` or evaluating baseline drift.

## Group Guidelines & Governance Rules (TOON v4.4.0)

```toon
group_rules[3	]{rule_id	priority	scope	directive}:
	GRP-BMK-01	tier_3_5	baseline_integrity	Preserve canonical HEXACO psychometric vectors and lexical anchors so benchmark drift scores remain reproducible across model updates.
	GRP-BMK-02	tier_3_5	multi_group_mobility	Allow benchmark personas to join secondary operational groups (e.g., Creative_Studio or Systems_and_Ops) without altering their primary baseline profile.
	GRP-BMK-03	tier_3_5	audit_traceability	Log every structural or psychometric adjustment in Healing_Rollback_Register.md before running drift_probe_runner.py.
```

## Linked Group Members
<!-- AUTO-SYNC:GROUP-MEMBERS:START -->
| Persona | Priority Rank | All Active Groups | Domain | Master Profile | Diagnostic Report |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Aurora** | Primary (1) | `Benchmark_Examples` | `creative_writing` | [[Aurora_Master_Profile_v3|Aurora]] | [[Aurora_Diagnostic_Report_v3|Report]] |
| **Kael** | Primary (1) | `Benchmark_Examples` | `tactical_strategy` | [[Kael_Master_Profile_v3|Kael]] | [[Kael_Diagnostic_Report_v3|Report]] |
| **Lyra** | Primary (1) | `Benchmark_Examples` | `creative_writing` | [[Lyra_Master_Profile_v3|Lyra]] | [[Lyra_Diagnostic_Report_v3|Report]] |
| **Solis** | Primary (1) | `Benchmark_Examples` | `epistemic_research` | [[Solis_Master_Profile_v3|Solis]] | [[Solis_Diagnostic_Report_v3|Report]] |
| **Vesper** | Primary (1) | `Benchmark_Examples` | `systems_architecture` | [[Vesper_Master_Profile_v3|Vesper]] | [[Vesper_Diagnostic_Report_v3|Report]] |
<!-- AUTO-SYNC:GROUP-MEMBERS:END -->
