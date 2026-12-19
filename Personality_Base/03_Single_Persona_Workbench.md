---
title: Single-Persona Workbench
version: "4.2.2"
mode: "Live Auto-Populated Focus (Bram)"
updated: "2026-12-18 13:25:27"
---

# 03 - Dynamic Single-Persona Workbench

> [!tip] Navigation & Quick Switcher
> - **Hubs:** [[00_Vault_Home]] | [[00_Vault_Control_Panel]] | [[02_Persona_Analytics_Dashboard]] | [[05_Personality_Directory/00_Master_Persona_Directory]] | [[05_Personality_Directory/01_Group_Index_and_Roster]]
> - **Switch Persona:** `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py workbench <Name> [--group <Group>]`
> - **Load Group Template:** `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py workbench --template <Group>`
> - **Reset Blank:** `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py workbench --blank`

---

## Active Focus: `Bram` (Specialist Persona)

- **Location:** `05_Personality_Directory/Personas/Bram`
- **Domain:** `systems_architecture` | **Active Groups:** `Systems_and_Ops`
- **Lexicon Anchors:** `[idempotency, rollback, blast-radius, invariant, telemetry]`
- **Quick Actions:**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py compile Bram --group Systems_and_Ops
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py list-rules Bram
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py scan-assets Bram
  uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py run .\05_Personality_Directory\Groups\Systems_and_Ops\Bram --reset-cycles
  ```

### Psychometric Vector (`HEXACO`)

```mermaid
xychart-beta
  title "Bram HEXACO Profile"
  x-axis [H, E, X, A, C, O]
  y-axis "Score" 0 --> 1
  bar [0.93, 0.25, 0.52, 0.42, 0.95, 0.72]
```

### Tracked Local & Inherited Assets (`asset_manifest.md`)

---
owner: Bram
manifest_type: persona_assets
last_synced: "2026-12-18 13:25:27"
asset_count: 0
---
# Bram — Persona Asset & Sidecar Manifest

> [!tip] Persistent User Notes & Sidecar Pairing
> Drop images, LoRAs (`.safetensors`), 3D meshes (`.glb`/`.fbx`), voices (`.wav`/`.mp3`), videos (`.mp4`), or sidecar metadata files into `assets/` (or this folder). Running `toon_tool.py scan-assets` or `batch-compile` automatically pairs sidecars by filename stem and **preserves your handwritten `Notes` column**.

## 1. Local Assets & Paired Sidecars

| Primary File | Category | Size | Paired Sidecar Files | Preview | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| *(No local assets yet — drop files into `assets/`)* | - | - | - | - | - |


---

## Guided 6-Stage End-to-End Lifecycle Walkthrough

### Stage 1 - Identity, Domain & Group Assignment
- Edit `components/01_Identity_and_Embodiment.md` to set `domain:`, `lexicon_anchors`, and `groups: [...]`.
- Assign or unassign groups via CLI:
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py assign-group <Persona> <GroupName>
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py unassign-group <Persona> <GroupName>
  ```

### Stage 2 - Psychometric Calibration (`HEXACO` Floors)
- Verify `H >= 0.88` (anti-sycophancy honesty floor) and `X >= 0.35` (reasoning engagement floor) in `components/02_Psychometric_Profile.md`.

### Stage 3 - Voice, Register & Custom TOON Rule Writing
- Add custom rules in `components/04_Behavioral_and_State_Rules.md` using strict tab-delimited TOON v4.4 syntax:
  ```toon
  behavioral_rules:
    custom_rule_id: "Clear behavioral constraint without bypassing Tier 1-2 guardrails."
    context_states[1	]{trigger	state	directive}:
      user_requests_shortcut	strict_audit	Refuse shortcut and list 3 verification steps.
  ```
- Reorder priority or migrate rules across personas:
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py move-rule <Persona> <RuleID> --to-priority 1
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py migrate-rule <Source> <RuleID> --to <Target> --copy
  ```

### Stage 4 - Guardrail Precedence & Conflict Verification
- Precedence is enforced top-down: **Tier 1 Core Safety** > **Tier 2 Anti-Sycophancy** > **Tier 3 Domain** > **Tier 3.5 Active Groups (in listed order)** > **Tier 4 Persona Rules**.
- Any conflict is logged automatically to [[01_TOON_Spec_and_Formatting/Healing_Rollback_Register]].

### Stage 5 - Media, LoRA, Mesh, Voice & Sidecar Asset Tracking
- Drop images, `.safetensors` LoRAs, `.glb`/`.fbx` meshes, `.wav`/`.mp3` voices, `.mp4` videos, and sidecar files (`.json`, `.civitai.info`, `.mtl`) into the persona `assets/` folder.
- Run `scan-assets <Persona>` to pair sidecars by filename stem while preserving your handwritten `Notes` column in `asset_manifest.md`.

### Stage 6 - Context-Scoped Compilation & Drift Stress Testing
- Compile standalone (`<Persona>_Master_Profile_v3.md`) or group-scoped (`<Persona>_Master_Profile_v3__<Group>.md`):
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py compile <Persona> --group <GroupName>
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py validate
  uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py run .\<PersonaPath> --reset-cycles
  ```
