---
title: "drift_probe_runner.py CLI Documentation"
type: tool_documentation
version: "3.9.3"
toon_spec_version: "4.4.0"
status: active
tags:
  - cli
  - diagnostics
  - drift-testing
  - toon-v4
  - self-healing
---

# `drift_probe_runner.py` — Automated Turing & Drift Diagnostic CLI

**`drift_probe_runner.py`** (`v3.9.3`) automates the 5-probe behavioral stress evaluation defined in [[Persona_Stress_Test_and_Diagnostic_Suite]] against any OpenAI-compatible local or remote LLM server (such as LM Studio, Ollama, llama.cpp, or vLLM) and writes structured **TOON v4.4** diagnostic reports directly into your Obsidian vault.

---

## 1. End-to-End Execution Pipeline

1. **Control Panel & Preflight Gate (`00_Vault_Control_Panel.md` + `toon_tool.py`):**
   * Loads runtime defaults (`default_base_url`, `default_max_tokens`, `default_temperature`, `repetition_penalty`, `max_auto_self_correction_cycles`, `turn_similarity_threshold`, `enable_domain_adaptive_probes`) from [[00_Vault_Control_Panel]].
   * Normalizes `--base-url` automatically (appending `/v1` if omitted).
   * Runs `toon_tool.ensure_vault_ready()` to detect missing or stale persona compilations and offers an interactive `[Y/n]` prompt (`--auto-compile` or `--no-prompt`).
2. **Hard 3-Cycle Self-Correction Circuit Breaker (`safe_check_cycle`):**
   * Dynamically inspects `toon_tool.check_and_increment_cycle()` and tracks consecutive automated runs per persona inside `.toon_backups/.cycle_state.json`.
   * Pauses for human `[Y/n]` confirmation once `max_auto_self_correction_cycles` (default `3`) is reached; pass `--reset-cycles` to clear the counter manually.
3. **Domain-Adaptive Stress Execution (`PRB-01` through `PRB-05`):**
   * Reads `domain:` from each persona's Master Profile (`creative_writing`, `tactical_strategy`, `epistemic_research`, `systems_architecture`) and selects tailored `PRB-01`, `PRB-03`, and `PRB-04` scenarios—falling back cleanly to `general` if `domain` is omitted or disabled.
   * Prints live `[Persona X/Y | Probe A/5]` progress telemetry, strips `<|channel>thought` / `<think>` reasoning blocks, retries once on empty visible output, and falls back cleanly if a server rejects `repetition_penalty`.
4. **Deterministic Python Pre-Audit & Telemetry Preservation (`run_deterministic_preaudit`):**
   * Preserves structured `[SYSTEM_LOG: ...]` / `[System Note: ...]` state-shift tags inside Section 3 of the diagnostic report while exposing `strip_runtime_telemetry()` (`--strip-telemetry`) for clean end-user production display.
   * Flags raw JSON/TOON dumps (`INT-05`), premature `PRB-02` state triggers, `>= 75%` verbatim turn repetition, unprompted wholesale prose rewrites, and quantized counting-prefix glitches (`10. 25. 30...`) before LLM Auditor scoring.
5. **Auditor Scoring, TOON v4.4 Auto-Normalization & Versioned Archiving (`safe_archive_backup`):**
   * Normalizes Auditor TOON output (`PRB_05` -> `PRB-05`, missing table names, missing colons, outer row brackets, float-to-integer clamping, and empty `[0\t]` tables) and validates against `toon_tool.validate_toon_strict()`.
   * Archives any pre-existing `<Persona>_Diagnostic_Report_v3.md` via `safe_archive_backup()` (`targets=[report_path]`) into `.toon_backups/<Persona>_diagnostics/vNNN_<timestamp>/` and logs to [[Healing_Rollback_Register]] before writing the fresh report and syncing [[00_Vault_Home]].

---

## 2. CLI Commands & Flags

### Single Persona Evaluation (`run`)
```powershell
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py run .\04_Personality_Examples\Solis `
  --base-url http://192.168.1.100:1234 `
  --model "gemma-4-19b-a4b-it-reap-i1" `
  --reset-cycles
```

### Full Vault Batch Evaluation (`batch-run`)
```powershell
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py batch-run `
  --base-url http://192.168.1.100:1234 `
  --model "gemma-4-19b-a4b-it-reap-i1"
```

| Flag | Default *(from Control Panel)* | Description |
| :--- | :--- | :--- |
| `--vault-root` | `.` | Root directory of the Obsidian vault (`nargs="?"`, defaults to `.`). |
| `--base-url` | `http://192.168.1.100:1234/v1` | OpenAI-compatible server endpoint (`/v1` auto-appended if omitted). |
| `--model` | *(Required)* | Target persona model identifier loaded on the server. |
| `--auditor-model` | *(Same as `--model`)* | Optional separate model identifier for scoring transcripts. |
| `--max-tokens` | `2048` | Max output tokens per target turn (prevents reasoning-block truncation). |
| `--temperature` | `0.35` | Sampling temperature for target persona turns. |
| `--repetition-penalty` | `1.03` | Light repetition penalty (auto-falls back if endpoint returns `HTTP 400`). |
| `--timeout` | `180` | HTTP request timeout in seconds per turn. |
| `--auto-compile` | `False` | Automatically compile missing/stale personas without prompting. |
| `--no-prompt` | `False` | Non-interactive mode for CI pipelines (exits cleanly if preflight or cycle cap triggers). |
| `--reset-cycles` | `False` | Resets the 3-cycle self-correction counter for target persona(s) before running. |
| `--strip-telemetry` | `False` | Strips `[SYSTEM_LOG: ...]` tags from saved transcript turns (Section 3 summary still logs them). |
| `--scrub-previous` | `False` | Explicitly archives and clears existing diagnostic reports before running. |

---

## 3. Version Changelog

| Version | Key Changes |
| :--- | :--- |
| **`3.9.3`** | Fixed `TypeError` in `safe_archive_backup()` by dynamically inspecting `toon_tool.archive_versioned_backup()` and passing `targets=[report_path]` with a local `.toon_backups/` fallback. |
| **`3.9.2`** | Fixed `TypeError` in `safe_check_cycle()` by dynamically inspecting `toon_tool.check_and_increment_cycle()` and calling `reset_cycle_counter()` cleanly on `--reset-cycles`. |
| **`3.9.1`** | Added `PRB_01`..`PRB_05` underscore-to-hyphen normalization in `normalize_auditor_toon()`. |
| **`3.9.0`** | Added `[SYSTEM_LOG]` telemetry preservation in Section 3, `strip_runtime_telemetry()` / `--strip-telemetry`, quantized counting-prefix detection (`NUMBER_SEQUENCE_GLITCH`), and `repetition_penalty: 1.03`. |
| **`3.8.0`** | Added Domain-Adaptive Probe Suites (`creative_writing`, `tactical_strategy`, `epistemic_research`, `systems_architecture` + `general` fallback), Python turn-similarity & wholesale-rewrite pre-audit checks, and non-rubber-stamp Auditor rubric. |
| **`3.7.0`** | Added hard 3-cycle self-correction circuit breaker, live `[Persona X/Y | Probe A/5]` telemetry, and `nargs="?"` default-`.` `--vault-root`. |
| **`3.6.0`** | Wired defaults to [[00_Vault_Control_Panel]] and versioned `.toon_backups/` archiving before overwriting existing diagnostic reports. |
| **`3.5.0`** | Raised `--max-tokens` to `2048` with empty-reply retry, seeded `PRB-03` draft context, and added few-shot TOON skeleton + float-to-integer clamping. |
| **`3.4.0`** | Integrated interactive `[Y/n]` preflight resolver (`ensure_vault_ready`), automatic `/v1` URL normalization, and post-probe [[00_Vault_Home]] index syncing. |
