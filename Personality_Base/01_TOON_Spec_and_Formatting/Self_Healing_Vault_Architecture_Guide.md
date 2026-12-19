---
title: Self-Healing Vault Architecture & Governance Guide
version: "4.5.3"
status: active
last_updated: "2026-12-19"
tags:
  - architecture
  - self-healing
  - governance
  - v4-5-3
---

# Self-Healing Vault Architecture & Governance Guide (`v4.5.3`)

The **Personality Base** vault enforces a deterministic, self-healing architecture where every automated structural repair, file relocation, deduplication, or syntax normalization is snapshotted to `.toon_backups/` and audited inside `01_TOON_Spec_and_Formatting/Healing_Rollback_Register.md`.

---

## 1. Unified Flat-Registry + Soft-Group Topology (`v4.5.3`)

* **Single Canonical Persona Home (`05_Personality_Directory/Personas/**`):** All personas live inside dedicated folders under `Personas/` (supporting recursive discovery for optional nested subfolders). Group membership is stored as a soft-linked list (`groups: [Primary, Secondary]`) inside `01_Identity_and_Embodiment.md`.
* **Zero-Move Group Mobility:** Calling `assign-group` or `unassign-group` updates metadata and re-renders `01_Group_Index_and_Roster.md` plus the `<!-- AUTO-SYNC:GROUP-MEMBERS -->` table inside each group's `_Group_Template_and_Rules.md` without moving files on disk.
* **Isolated Backup Indexing (`Index.base`):** Active Obsidian Bases views filter out `.toon_backups/` (`!file.path.contains(".toon_backups")`), while a dedicated `Self-Healing Backup Snapshots (.toon_backups)` view keeps archived snapshots browsable without cluttering live rosters.

---

## 2. Precedence Hierarchy (Tier 1 – Tier 4)

1. **Tier 1 — Immutable Safety & System Guardrails (`05_Inherited_Guardrails.md`):** Hard safety boundaries that cannot be overridden by any persona or group rule.
2. **Tier 2 — Vault Control Panel (`00_Vault_Control_Panel.md`):** Centralized network endpoints (`default_base_url`), model defaults, and psychometric floor thresholds.
3. **Tier 3 — Persona Core Components (`01` – `04`):** Individual identity, HEXACO psychometric profile, voice/lexicon anchors, and operational cognitive loop.
4. **Tier 3.5 — Context-Activated Soft Group Rules (`05_Personality_Directory/Groups/<GroupName>/_Group_Template_and_Rules.md`):** Injected dynamically when compiling with `--group <GroupName>`, resolved in priority order with collisions logged as `MULTI_GROUP_CONFLICT`.
5. **Tier 4 — Session / User Prompt Context:** Runtime task framing and dynamic filter triggers.

---

## 3. Self-Healing Repair Registry (`13 Automated Layers`)

```toon
self_healing_registry[13	]{layer_id	repair_code	trigger_command	target_scope	recovery_action}:
	SHL-01	HEAL_TOON_TABLE	validate / batch-compile	*_Diagnostic_Report_v3.md	Flattens wrapped multi-line TOON table headers and converts space-padded rows to strict tab delimiters.
	SHL-02	VALIDATE_NESTED_TOON	validate	All *.md files	Parses keyed-array bracket headers and deeper-indented nested row sub-blocks without false row-count errors.
	SHL-03	HEAL_TOON_TABS	batch-compile / validate	All *.md files	Restores strict tab delimiters in any TOON table where external edits expanded tabs into spaces.
	SHL-04	HEAL_GROUP_TEMPLATE_NAME	batch-compile / validate	05_Personality_Directory/Groups/*	Normalizes prefixed group template filenames (<Group>__Group_Template_and_Rules.md) to _Group_Template_and_Rules.md.
	SHL-05	MIGRATE_DIRECTORY	migrate-directory	04_Personality_Examples & Groups/*	Archives legacy folders to .toon_backups/, relocates all personas into Personas/, soft-links Benchmark_Examples, and heals path links.
	SHL-06	HEAL_COMPONENT_PATH	batch-compile / compile	Personas/**/components/*	Relocates misplaced 01-05 component files into components/ and strips redundant persona filename prefixes.
	SHL-07	DEDUPLICATE_PROFILE	batch-compile / compile	Vault-wide *.md	Archives and removes stale duplicate *_Master_Profile_v3.md copies outside each persona's canonical folder.
	SHL-08	HEAL_LEXICON_ANCHORS	batch-compile / compile	03_Voice_and_Style.md	Backfills domain-matched lexicon_anchors when missing so Index.base and Master Profiles remain complete.
	SHL-09	HEAL_DOMAIN_TAG	batch-compile / compile	01_Identity_and_Embodiment.md	Aligns generic domain tags with explicit group/persona domain specializations.
	SHL-10	MULTI_GROUP_CONFLICT	compile --group	Compiled *_Master_Profile_v3__*.md	Resolves overlapping RuleIDs across multiple active soft groups by priority rank and logs collisions.
	SHL-11	PRESERVE_ASSET_NOTES	sync-assets / batch-compile	asset_manifest.md	Matches files by filename stem across extension conversions while preserving manual human Notes columns.
	SHL-12	STALE_PID_RECOVERY	watch --background / --status	.toon_backups/toon_watch.pid	Detects dead watcher PIDs, cleans up stale lockfiles, and prevents duplicate background watcher processes.
	SHL-13	AUTO_GROUP_ROSTER_MARKERS	sync-indexes / batch-compile	_Group_Template_and_Rules.md	Appends Linked Group Members AUTO-SYNC markers to any group template lacking them and syncs member tables.
```

---

## 4. Architecture Changelog (`v4.3.0` – `v4.5.3`)

```toon
arch_changelog[4	]{version	date	milestone}:
	4.5.3	2026-12-19	Completed Flat-Registry + Soft-Group migration (05_Personality_Directory/Personas/), bidirectional group member rosters, and full 109-file TOON v4.4.0 validation.
	4.4.9	2026-12-19	Integrated automatic pre-validation and pre-compile TOON table self-healing with --no-heal read-only override.
	4.3.9	2026-12-19	Added global duplicate profile cleanup, component filename normalization, and separate .toon_backups view in Index.base.
	4.2.8	2026-12-19	Modularized drift_probe_runner into 3 single-responsibility scripts and centralized LM Studio endpoints in 00_Vault_Control_Panel.md.
```
