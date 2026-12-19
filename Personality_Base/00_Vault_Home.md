---
title: "Personality Base — Vault Home & Operations Hub"
version: "4.5.3"
toon_spec: "4.4.0"
status: "active"
tags: [vault-home, index, dashboard, governance]
---

# Personality Base — Vault Home (`v4.5.3`)

Welcome to the **Personality Base** vault—a self-healing, TOON v4.4.0-compliant persona engineering workspace built around a unified canonical persona registry (`05_Personality_Directory/Personas/`) and bidirectional soft-linked groups (`05_Personality_Directory/Groups/`).

---

## 1. Core Navigation & Hubs

* **Control Panel & Endpoints:** [[00_Vault_Control_Panel]]
* **Creation Methodology & Playbook:** [[00_Personality_Creation_Playbook_v3]]
* **TOON & Psychometric Glossary:** [[01_Personality_and_TOON_Glossary]]
* **Master Persona Directory (A–Z Phonebook):** [[00_Master_Persona_Directory]]
* **Group Index & Soft-Link Roster:** [[01_Group_Index_and_Roster]]
* **Persona Analytics & HEXACO Dashboard:** [[02_Persona_Analytics_Dashboard]]
* **Single-Persona Workbench:** [[03_Single_Persona_Workbench]]
* **Live Vault Database (`Index.base`):** [[Index.base]]
* **Self-Healing Vault Architecture:** [[Self_Healing_Vault_Architecture_Guide]]
* **TOON CLI & Watcher Documentation:** [[toon_tool_Documentation]]

---

## 2. Active Persona Roster (`05_Personality_Directory/Personas/`)

<!-- AUTO-SYNC:PERSONA-ROSTER:START -->
| Persona | Location / Group | Domain | Master Profile | Diagnostic Report |
| :--- | :--- | :--- | :--- | :--- |
<!-- AUTO-SYNC:PERSONA-ROSTER:END -->

---

## 3. Soft-Linked Group Hubs (`05_Personality_Directory/Groups/`)

Group folders store **only** shared rules (`_Group_Template_and_Rules.md` with auto-synced `<!-- AUTO-SYNC:GROUP-MEMBERS -->` member tables) and shared group assets (`assets/` + `_Group_Asset_Manifest.md`):

* **[[Benchmark_Examples/_Group_Template_and_Rules|Benchmark_Examples]]** — Reference benchmark personas (`Aurora`, `Kael`, `Lyra`, `Solis`, `Vesper`)
* **[[Creative_Studio/_Group_Template_and_Rules|Creative_Studio]]** — Narrative craft, worldbuilding, and visual styling (`Mira`)
* **[[Research_and_Analysis/_Group_Template_and_Rules|Research_and_Analysis]]** — Epistemic synthesis, falsification, and verification (`Talia`)
* **[[Systems_and_Ops/_Group_Template_and_Rules|Systems_and_Ops]]** — Infrastructure, pipelines, and deterministic ops (`Bram`)

---

## 4. Essential CLI Commands (`uv run`)

```powershell
# Compile all 8 personas, sync phonebook, group member tables, asset manifests, and README.md
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py batch-compile

# Validate strict TOON v4.4.0 across all vault files (with automatic pre-validation self-healing)
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py validate

# Assign or remove a soft group link without moving any persona files on disk
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py assign-group <Persona> <GroupName>
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py unassign-group <Persona> <GroupName>

# Start or inspect the cross-platform background auto-compile watcher
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py watch --background
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py watch --status
```

---

## 5. Live Vault Database (`Index.base`)

![[Index.base]]
