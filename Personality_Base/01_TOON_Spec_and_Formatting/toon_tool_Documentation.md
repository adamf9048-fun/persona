---
title: "TOON Tool CLI & Self-Healing Operations Guide"
version: "4.1.7"
status: "Active"
last_updated: "2026-12-15"
tags:
  - governance
  - cli-reference
  - toon-v4
  - self-healing
---

# TOON Tool CLI & Self-Healing Operations Guide (`v4.1.7`)

`toon_tool.py` (paired with its modular operations engine `toon_ops_v4.py`) is the deterministic compiler, validator, rule-refactoring engine, legacy importer, and visual dashboard generator for the Personality Base vault.

---

## 1. Architecture & Obsidian Native Revision Integration

* **Modular Split (`toon_tool.py` + `toon_ops_v4.py`):** `toon_tool.py` handles CLI parsing, TOON v4.4 validation, single/batch compilation, governance audits, and versioned backups, while `toon_ops_v4.py` handles rule priority reordering, cross-persona migration, legacy sheet imports, and Mermaid visual dashboard generation.
* **Atomic In-Place Writes (`write_text_in_place`):** All updates to existing Markdown files write atomically in-place (`path.write_text`) rather than deleting and recreating files. This preserves continuous snapshot history inside **Obsidian's native File Recovery** plugin (`Settings -> Core plugins -> File recovery`) while simultaneously archiving versioned snapshots under `.toon_backups/` for CLI rollbacks.
* **Centralized Configuration (`[[00_Vault_Control_Panel]]`):** Reads `rollback_retention_versions`, `max_auto_self_correction_cycles`, `preserve_obsidian_file_recovery_in_place`, and `auto_render_analytics_dashboard` directly from `00_Vault_Control_Panel.md`.

---

## 2. Core CLI Commands

Run all commands from the vault root (`D:\AI_WorkSpace\AIWorkspace_Obsidian\Personality_Base\`):

### Validation & Compilation
* **Validate Entire Vault (Default `.`):**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py validate
  ```
* **Batch-Compile All Personas, Sync Indexes & Render Visual Dashboard:**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py batch-compile
  ```
* **Sync Vault Indexes & Refresh `[[02_Persona_Analytics_Dashboard]]`:**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py sync-indexes
  ```

### Governance, Self-Healing & Rollbacks
* **Audit Governance Registry & Run `[Y/n]` Auto-Healing:**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py check-governance
  ```
* **Restore Most Recent Versioned Backup:**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py rollback --last
  ```
* **Manually Scrub Latest Version Snapshot (Explicit Cleanup):**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py scrub-last
  ```
* **Reset 3-Cycle Self-Correction Circuit Breaker:**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py --reset-cycles
  ```

---

## 3. Portable Rule Reordering & Migration (`v4.1.7`)

Every rule in `04_Behavioral_and_State_Rules.md` (`behavioral_rules` key-value rules and `context_states` tabular rows) and custom override in `05_Inherited_Guardrails.md` is addressable by `RuleID` and ranked `#1..#N` in priority order.

* **Inspect Addressable Rules & Priority Order:**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py list-rules Kael
  ```
* **Reorder Rule Priority (With Automatic Backup & Recompile):**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py move-rule Kael user_loops_or_demands_rewrite --up
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py move-rule Kael user_loops_or_demands_rewrite --to-priority 1
  ```
* **Migrate or Clone a Rule to Another Persona or Shared Guardrail:**
  ```powershell
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py migrate-rule Kael user_social_distraction --to Aurora --copy
  uv run .\01_TOON_Spec_and_Formatting\toon_tool.py migrate-rule Kael user_social_distraction --to-guardrail Persona_Integrity_and_Anti_Sycophancy.md --copy
  ```

---

## 4. Legacy Personality Sheet Importer (`import-legacy`)

Converts older single-file or outdated-TOON persona sheets into the modern 5-component modular structure:

```powershell
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py import-legacy .\path\to\Old_Persona_Sheet.md --name Nova
```

* **What `import-legacy` Automates:**
  1. Archives the untouched raw file into `.toon_backups/legacy_imports/`.
  2. Upgrades legacy comma/pipe TOON headers (`[N]{a,b}:`) to canonical tab-delimited TOON v4.4 (`[N\t]{a\tb}:`).
  3. Splits content into `01_Identity_and_Embodiment.md` through `05_Inherited_Guardrails.md`, backfilling `domain`, `lexicon_anchors`, `social_boundary`, `telemetry`, and `[[Persona_Integrity_and_Anti_Sycophancy]]`.
  4. Enforces `hexaco_H >= 0.88` and `hexaco_X >= 0.35`, validates TOON v4.4, compiles `*_Master_Profile_v3.md`, and updates `[[02_Persona_Analytics_Dashboard]]`.

---

## 5. Visual Analytics & Rule-Delta Dashboard (`render-dashboard`)

```powershell
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py render-dashboard
```

Generates `02_Persona_Analytics_Dashboard.md` with:
* **Section 1:** Cross-roster HEXACO vector comparison table and native Mermaid bar charts.
* **Section 2:** Mermaid `quadrantChart` plotting `Agreeableness` vs. `Extraversion` (using Mermaid-safe unparenthesized axis labels).
* **Section 3 (Hybrid Layout):**
  * **Shared Inherited Baseline Callout** summarizing Tier 1–3 inherited rules once.
  * **Section 3A:** Cross-Persona Scenario Comparison Matrix (`PRB-02`, `PRB-03`, `PRB-04`, Telemetry Hygiene, Register).
  * **Section 3B:** Collapsible `> [!abstract]-` per-persona rule priority cards separated by `---` dividers with flattened single-line table cells and pre-filled `move-rule` / `migrate-rule` snippets.

---

## 6. Changelog (`v4.0.0` – `v4.1.7`)

* **`v4.1.7`:** Flattened multi-line cell summaries (`_sanitize_md_cell`), escaped pipes/backticks, and added `---` dividers between collapsible persona cards in `02_Persona_Analytics_Dashboard.md` so Obsidian renders all 5 cards cleanly.
* **`v4.1.1` – `v4.1.6`:** Replaced parenthesized Mermaid `quadrantChart` axis labels, eliminated circular imports between `toon_tool.py` and `toon_ops_v4.py`, and upgraded `parse_persona_rules` to capture both `context_states` rows and `behavioral_rules` key-value entries.
* **`v4.0.0`:** Introduced `toon_ops_v4.py`, `list-rules`, `move-rule`, `migrate-rule`, `import-legacy`, `render-dashboard`, and atomic in-place writes for Obsidian native File Recovery.
