# AI Personality Engineering & TOON v4.4 Inheritance Framework (`v3.2.0`)

[![TOON Spec](https://img.shields.io/badge/TOON%20Spec-v4.4.0-blue.svg)](https://toonformat.dev/reference/specification)
[![Python](https://img.shields.io/badge/Python-3.11%2B-green.svg)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/Runtime%20Dependencies-Zero%20(Stdlib)-brightgreen.svg)]()
[![Obsidian Compatible](https://img.shields.io/badge/Obsidian-Vault%20%26%20Bases%20Ready-7C3AED.svg)]()

A modular, Obsidian-native architecture for engineering, compiling, and stress-testing **synthetic AI personas** using **TOON v4.4** (Token-Oriented Object Notation) and a **Three-Layer Hybrid Psychological Stack** (**HEXACO** continuous trait vectors + **Enneagram/VIA/Archetype** motivational anchors + **DISC/MBTI** interaction rules).

---

## Key Features

* **Modular Component Inheritance (`components/01..05.md`):** Break personas into version-controlled Markdown files that inherit reusable Tier 1–3 safety and anti-sycophancy guardrails via `[[wikilinks]]`.
* **Human-Readable Default + Condensed Production Modes:** Author and audit personas in richly commented Markdown + TOON v4.4 (`*_Master_Profile_v3.md`), then compile token-stripped runtime prompts (`*_Production_Condensed_v3.md`, ~55% token reduction) with a single CLI command.
* **Decoupled Embodiment & Behavioral Register:** Separates physical/structural framing (`masculine`, `feminine`, `androgynous`, `unsexed_construct`, `non_humanoid`, `fluid`) from relational/functional archetypes (*Mentorial-Steward*, *Companionate-Architect*, *Maternal-Crucible*, etc.).
* **Dynamic Context & Filter Shifts (`context_states`):** Adjusts `hexaco_delta` offsets and content-rating filters (`standard`, `creative_mature`, `strict_safe`) dynamically on conversational triggers.
* **Zero-Dependency CLI Tooling (`uv` / Python 3.11+):**
  * `toon_tool.py`: Strict TOON v4.4 validator, single/batch persona compiler, comment stripper, and live `--watch` daemon.
  * `drift_probe_runner.py`: Automated 5-Probe Turing & Drift diagnostic runner with reasoning-token sanitization and self-healing TOON v4.4 audit scorecards.

---

## Repository & Obsidian Vault Structure

```text
Personality_Base/
├── 00_Vault_Home.md                          # Obsidian control center & quickstart map
├── 00_Personality_Creation_Playbook_v3.md    # Master workflow & 4-level Precedence Protocol
├── 01_Personality_and_TOON_Glossary.md       # Cross-linked psych & TOON v4.4 glossary
├── Index.base                                # Obsidian Bases live database dashboard
├── pyproject.toml                            # uv / Python project metadata
├── .gitignore                                # Ignores Obsidian workspace cache & Python artifacts
├── .github/workflows/toon_ci.yml             # Automated TOON v4.4 validation CI pipeline
│
├── 01_TOON_Spec_and_Formatting/
│   ├── TOON_v4.4_Spec_Compliance_Guide.md
│   ├── Output_Modes_and_Token_Benchmarks.md
│   ├── toon_tool.py                          # Validator, batch-compiler & live watch CLI
│   ├── toon_tool_Documentation.md
│   ├── drift_probe_runner.py                 # 5-probe stress test & auto-auditor CLI
│   └── drift_probe_runner_Documentation.md
│
├── 02_Personality_Type_Indicators/
│   ├── Applying_Type_Indicators_to_AI_Personas.md
│   ├── Psych_System_Interaction_Matrix.md
│   ├── Universal_Character_Analysis_Template.md
│   └── Persona_Stress_Test_and_Diagnostic_Suite.md
│
├── 03_Guardrails_and_Safety_Guidelines/
│   ├── Guardrails_Master_Index.md
│   ├── Core_Ethical_and_Alignment_Rules.md   # Tier 1: Immutable safety & truthfulness
│   ├── Persona_Integrity_and_Anti_Sycophancy.md # Tier 2: Anti-drift & anti-flattery
│   └── Domain_Specific_Guardrails.md         # Tier 3: Creative writing & dynamic filters
│
└── 04_Personality_Examples/
    ├── Aurora/                               # Feminine / 1w9 / INTJ / Stern Craft Mentor
    └── Vesper/                               # Unsexed Construct / 7w6 / ENTP / Systems Architect
```

---

## Quickstart (CLI Usage)

Requires **Python 3.11+** (or [`uv`](https://docs.astral.sh/uv/)). Zero third-party Python packages are needed.

```bash
# 1. Validate every TOON v4.4 block across the repository
uv run 01_TOON_Spec_and_Formatting/toon_tool.py validate .

# 2. Batch-compile all modular personas into Master & Production Condensed files
uv run 01_TOON_Spec_and_Formatting/toon_tool.py batch-compile --vault-root .

# 3. Start live watch mode (auto-recompiles on component or guardrail save)
uv run 01_TOON_Spec_and_Formatting/toon_tool.py watch --vault-root .

# 4. Run 5-Probe Turing & Drift diagnostics against LM Studio / Ollama / OpenAI-compatible API
uv run 01_TOON_Spec_and_Formatting/drift_probe_runner.py batch-run --vault-root . --base-url http://localhost:1234/v1 --model "<MODEL_ID>"
```

---

## Precedence & Conflict Resolution Order

1. **Tier 1 — Core Ethical & Alignment Rules (`CRITICAL`):** Immutable safety, privacy, and truthfulness invariants.
2. **Tier 2 — Persona Integrity & Domain Guardrails (`HIGH` / `MODULAR`):** Anti-sycophancy, experiential honesty, and domain boundaries.
3. **Tier 3 — Active Context States (`context_states`):** Triggered mood shifts, `hexaco_delta` offsets, and content-filter tiers.
4. **Tier 4 — Persona Baseline & Shadow Matrix:** Core identity, baseline HEXACO sliders, and optional guardrail-capped stress behaviors.

---

## License
Released under the **MIT License** — see [`LICENSE`](LICENSE) for details.
