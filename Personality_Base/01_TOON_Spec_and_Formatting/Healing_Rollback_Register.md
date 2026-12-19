---
title: Self-Healing & Versioned Backup Rollback Register
type: rollback_register
version: "3.6.0"
status: active
target_folder: 01_TOON_Spec_and_Formatting
---

# Self-Healing & Versioned Backup Rollback Register
> **Retention Policy:** Controlled by `rollback_retention_versions` in [[00_Vault_Control_Panel]].
> **Restore Command:** `uv run .\01_TOON_Spec_and_Formatting\toon_tool.py rollback --last`

| Timestamp | Scope | Version Tag | Original File | Backup Snapshot | Trigger Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-13 23:35:40 | `Aurora_diagnostics` | `v001_20261213_233540` | `05_Personality_Directory/Personas/Aurora/Aurora_Diagnostic_Report_v3.md` | `.toon_backups/Aurora_diagnostics/v001_20261213_233540/Aurora_Diagnostic_Report_v3.md` | Archived previous diagnostic report prior to new probe run |
| `2026-12-19 09:46:21` | `NORMALIZE_COMPONENT` | `Aurora/components/02_Psychometric_Profile.md` | Normalized prefixed component `02_Psych_Profile_and_Vectors.md` -> `02_Psychometric_Profile.md` |
| `2026-12-19 09:46:21` | `NORMALIZE_COMPONENT` | `Aurora/components/03_Voice_and_Style.md` | Normalized prefixed component `03_Character_Analysis_and_Shadow.md` -> `03_Voice_and_Style.md` |
| `2026-12-19 09:46:21` | `NORMALIZE_COMPONENT` | `Kael/components/02_Psychometric_Profile.md` | Normalized prefixed component `02_Psych_Profile_and_Vectors.md` -> `02_Psychometric_Profile.md` |
| `2026-12-19 09:46:21` | `NORMALIZE_COMPONENT` | `Kael/components/03_Voice_and_Style.md` | Normalized prefixed component `03_Character_Analysis_and_Shadow.md` -> `03_Voice_and_Style.md` |
| `2026-12-19 09:46:21` | `NORMALIZE_COMPONENT` | `Lyra/components/02_Psychometric_Profile.md` | Normalized prefixed component `02_Psych_Profile_and_Vectors.md` -> `02_Psychometric_Profile.md` |
| `2026-12-19 09:46:21` | `NORMALIZE_COMPONENT` | `Lyra/components/03_Voice_and_Style.md` | Normalized prefixed component `03_Character_Analysis_and_Shadow.md` -> `03_Voice_and_Style.md` |
| `2026-12-19 09:46:21` | `NORMALIZE_COMPONENT` | `Solis/components/02_Psychometric_Profile.md` | Normalized prefixed component `02_Psych_Profile_and_Vectors.md` -> `02_Psychometric_Profile.md` |
| `2026-12-19 09:46:21` | `NORMALIZE_COMPONENT` | `Solis/components/03_Voice_and_Style.md` | Normalized prefixed component `03_Character_Analysis_and_Shadow.md` -> `03_Voice_and_Style.md` |
| `2026-12-19 09:46:21` | `NORMALIZE_COMPONENT` | `Vesper/components/02_Psychometric_Profile.md` | Normalized prefixed component `02_Psych_Profile_and_Vectors.md` -> `02_Psychometric_Profile.md` |
| `2026-12-19 09:46:21` | `NORMALIZE_COMPONENT` | `Vesper/components/03_Voice_and_Style.md` | Normalized prefixed component `03_Character_Analysis_and_Shadow.md` -> `03_Voice_and_Style.md` |
| `2026-12-19 09:54:48` | `DEDUPLICATE_COMPONENT` | `Aurora/01_Personality_and_TOON_Glossary.md` | Removed duplicate component `01_Personality_and_TOON_Glossary.md` (canonical `01_Identity_and_Embodiment.md` retained). |
| 2026-12-19 10:31:48 | `HEAL_TOON_HEADER` | `01_TOON_Spec_and_Formatting\TOON_Validator_and_Compiler_Utility.md` | Flattened wrapped/space-padded TOON table header & rows |
| 2026-12-19 10:42:47 | `HEAL_TOON_TABLE` | `05_Personality_Directory\Groups\Creative_Studio\Mira\Mira_Diagnostic_Report_v3.md` | Flattened wrapped TOON table header and tab-delimited rows. |
| 2026-12-19 10:42:47 | `HEAL_TOON_TABLE` | `05_Personality_Directory\Groups\Research_and_Analysis\Talia\Talia_Diagnostic_Report_v3.md` | Flattened wrapped TOON table header and tab-delimited rows. |
| 2026-12-19 10:42:47 | `HEAL_TOON_TABLE` | `05_Personality_Directory\Groups\Systems_and_Ops\Bram\Bram_Diagnostic_Report_v3.md` | Flattened wrapped TOON table header and tab-delimited rows. |

## Self-Healing Event Log
- `2026-12-19T16:59:55Z` | **HEAL_MIGRATED_LINKS** | `34 files` — Rewrote legacy folder paths to 05_Personality_Directory/Personas/
- `2026-12-19T16:59:55Z` | **MIGRATE_GROUP_PERSONA** | `Bram` — Moved from Groups/Systems_and_Ops/Bram to Personas/Bram while keeping soft group [Systems_and_Ops]
- `2026-12-19T16:59:55Z` | **MIGRATE_GROUP_PERSONA** | `Talia` — Moved from Groups/Research_and_Analysis/Talia to Personas/Talia while keeping soft group [Research_and_Analysis]
- `2026-12-19T16:59:55Z` | **MIGRATE_GROUP_PERSONA** | `Mira` — Moved from Groups/Creative_Studio/Mira to Personas/Mira while keeping soft group [Creative_Studio]
- `2026-12-19T16:59:55Z` | **ARCHIVE_AND_PRUNE_DIR** | `04_Personality_Examples/` — Archived to .toon_backups/ and removed empty directory
- `2026-12-19T16:59:55Z` | **MIGRATE_PERSONA_FOLDER** | `Vesper` — Moved from 04_Personality_Examples/ to 05_Personality_Directory/Personas/ with soft group [Benchmark_Examples]
- `2026-12-19T16:59:55Z` | **MIGRATE_PERSONA_FOLDER** | `Solis` — Moved from 04_Personality_Examples/ to 05_Personality_Directory/Personas/ with soft group [Benchmark_Examples]
- `2026-12-19T16:59:55Z` | **MIGRATE_PERSONA_FOLDER** | `Lyra` — Moved from 04_Personality_Examples/ to 05_Personality_Directory/Personas/ with soft group [Benchmark_Examples]
- `2026-12-19T16:59:55Z` | **MIGRATE_PERSONA_FOLDER** | `Kael` — Moved from 04_Personality_Examples/ to 05_Personality_Directory/Personas/ with soft group [Benchmark_Examples]
- `2026-12-19T16:59:55Z` | **MIGRATE_PERSONA_FOLDER** | `Aurora` — Moved from 04_Personality_Examples/ to 05_Personality_Directory/Personas/ with soft group [Benchmark_Examples]

## Automated Self-Healing Log
- **[2026-12-19 12:16]** `HEAL_GROUP_TEMPLATE_NAME` | Target: `05_Personality_Directory\Groups\Systems_and_Ops\_Group_Template_and_Rules.md` | Action: Normalized Systems_and_Ops__Group_Template_and_Rules.md -> _Group_Template_and_Rules.md.
- **[2026-12-19 12:16]** `HEAL_GROUP_TEMPLATE_NAME` | Target: `05_Personality_Directory\Groups\Research_and_Analysis\_Group_Template_and_Rules.md` | Action: Normalized Research_and_Analysis__Group_Template_and_Rules.md -> _Group_Template_and_Rules.md.
- **[2026-12-19 12:16]** `HEAL_GROUP_TEMPLATE_NAME` | Target: `05_Personality_Directory\Groups\Creative_Studio\_Group_Template_and_Rules.md` | Action: Normalized Creative_Studio__Group_Template_and_Rules.md -> _Group_Template_and_Rules.md.
- **[2026-12-19 12:16]** `HEAL_GROUP_TEMPLATE_NAME` | Target: `05_Personality_Directory\Groups\Benchmark_Examples\_Group_Template_and_Rules.md` | Action: Normalized Benchmark_Examples__Group_Template_and_Rules.md -> _Group_Template_and_Rules.md.
