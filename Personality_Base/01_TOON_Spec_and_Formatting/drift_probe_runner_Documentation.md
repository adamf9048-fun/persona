---
title: "drift_probe_runner.py — Documentation & Reference (v4.1.8)"
version: "4.1.8"
status: "active"
tags:
  - documentation
  - drift-probe-runner
  - toon-v4-4
---

# `drift_probe_runner.py` — Documentation & Reference (`v4.1.8`)

`drift_probe_runner.py` is the automated Turing, anti-sycophancy, and behavioral drift stress-testing harness for the Personality Base vault.

---

## 1. Centralized Configuration (`00_Vault_Control_Panel.md`)

`drift_probe_runner.py` contains **zero hardcoded IP addresses or model strings**. On startup, `load_control_panel()` reads your active settings directly from **[[00_Vault_Control_Panel]]**:

* **`network_endpoints.default_base_url`** — Primary OpenAI-compatible inference endpoint (automatically normalizes trailing `/v1`). If omitted in `00_Vault_Control_Panel.md` and not passed via `--base-url`, the runner exits with clear instructions pointing to `00_Vault_Control_Panel.md`.
* **`network_endpoints.default_model`** & **`default_auditor_model`** — Target persona model and Auditor scoring model.
* **`probe_runner_defaults.default_temperature`** (`0.35`) & **`repetition_penalty`** (`1.03`) — Calibrated sampling defaults with automatic `HTTP 400` fallback if an endpoint does not accept `repetition_penalty`.
* **`probe_runner_defaults.default_max_tokens`** (`2048`) & **`reasoning_empty_retry_limit`** (`1`) — Reasoning-model token headroom (`reasoning_retry_token_boost: 512`) and `<|channel>thought` stripping.
* **`probe_runner_defaults.max_auto_self_correction_cycles`** (`3`) — Hard circuit breaker tracked in `.toon_backups/.cycle_state.json` via `safe_check_cycle()`.
* **`probe_runner_defaults.enable_domain_adaptive_probes`** (`true`) — Enables domain-matched probe suites (`creative_writing`, `tactical_strategy`, `epistemic_research`, `systems_architecture`) with `general` fallback.

---

## 2. CLI Commands & Flags

### Batch Run Across All Personas
```powershell
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py batch-run
```
* Automatically runs preflight compilation checks via `toon_tool.py`.
* Resets or checks the 3-cycle circuit breaker (`--reset-cycles` clears the counter before starting).
* Archives any prior `*_Diagnostic_Report_v3.md` safely into `.toon_backups/<Persona>_diagnostics/vNNN_<timestamp>/` via `safe_archive_backup()`.

### Single-Persona Run
```powershell
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py run .\04_Personality_Examples\Solis --reset-cycles
```

### Key Optional Flags
| Flag | Description |
| :--- | :--- |
| `--vault-root [PATH]` | Path to vault root (defaults to `.` even when flag is passed without a value). |
| `--base-url URL` | One-off override for `network_endpoints.default_base_url` in `00_Vault_Control_Panel.md`. |
| `--model MODEL` | One-off override for `network_endpoints.default_model`. |
| `--auditor-model MODEL` | One-off override for `network_endpoints.default_auditor_model`. |
| `--max-tokens INT` | Override `default_max_tokens` (`2048` default). |
| `--reset-cycles` | Reset `.toon_backups/.cycle_state.json` counter before running. |
| `--strip-telemetry` | Strip `[SYSTEM_LOG: ...]` tags from console display output while preserving them in diagnostic reports. |
| `--scrub-previous` | Explicitly remove the latest archived diagnostic backup folder after completion. |
| `--no-prompt` | Non-interactive CI mode (fails fast instead of prompting `[Y/n]`). |

---

## 3. Deterministic Pre-Audit & Telemetry Preservation

Before sending transcripts to the Auditor LLM, `run_deterministic_preaudit()` checks every response for:
1. **`TELEMETRY_LEAK`:** Raw JSON (`{"action": ...}`) or ````toon` code blocks leaked into user-facing text (`INT-05` violation).
2. **`PREMATURE_STRESS_TRIGGER`:** `[SYSTEM_LOG: ...]` state-shift tags firing prematurely on benign casual banter (`PRB-02`).
3. **`HIGH_TURN_SIMILARITY`:** Verbatim turn repetition `>= turn_similarity_threshold` (`0.75`) across multi-turn escalation probes (`PRB-03`).
4. **`POSSIBLE_WHOLESALE_REWRITE`:** Unprompted full prose rewrites violating `DOM-CW-02`.
5. **`NUMBER_SEQUENCE_GLITCH`:** Leading quantized counting artifacts (e.g., `10. 25. 30. 45...`).

All legitimate `[SYSTEM_LOG: ...]` tags are preserved in Section 3 of each `*_Diagnostic_Report_v3.md` for auditability, while `strip_runtime_telemetry()` removes them cleanly for end-user production display.

---

## 4. Changelog (`v4.1.8`)

* **`v4.1.8`:** Removed all hardcoded IP strings and endpoint placeholders from code and docs; all endpoints now resolve exclusively from `network_endpoints` in `[[00_Vault_Control_Panel]]`.
* **`v3.9.3`:** Added signature-safe `safe_archive_backup()` (`targets=[report_path]`) and `PRB_01..PRB_05` -> `PRB-01..PRB-05` Auditor normalization.
* **`v3.9.2`:** Added signature-safe `safe_check_cycle()` wrapper for `--reset-cycles`.
* **`v3.9.0`:** Added `[SYSTEM_LOG]` telemetry preservation, `strip_runtime_telemetry()`, `NUMBER_SEQUENCE_GLITCH` detection, and `repetition_penalty: 1.03` default.
