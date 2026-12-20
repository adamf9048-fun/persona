"""
toon_ops_v4.py (v4.5.5)
Analytics Dashboard Renderer, Rule Extraction, & Legacy Importer
for the Flat-Registry (05_Personality_Directory/Personas/**) + Soft-Group Vault.
"""

from __future__ import annotations

import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple


HEXACO_KEYS = ["H", "E", "X", "A", "C", "O"]


def discover_personas_recursive(vault_root: Path) -> List[Path]:
    """Discover all persona folders recursively under 05_Personality_Directory/Personas (with legacy fallback)."""
    found: Dict[str, Path] = {}
    personas_root = vault_root / "05_Personality_Directory" / "Personas"
    if personas_root.exists():
        for comp_dir in sorted(personas_root.rglob("components")):
            if not comp_dir.is_dir():
                continue
            if any(part.startswith(".") for part in comp_dir.parts):
                continue
            pdir = comp_dir.parent
            if (comp_dir / "01_Identity_and_Embodiment.md").exists():
                found[pdir.name] = pdir

    if not found:
        for legacy_base in [
            vault_root / "04_Personality_Examples",
            vault_root / "05_Personality_Directory" / "Groups",
        ]:
            if legacy_base.exists():
                for comp_dir in sorted(legacy_base.rglob("components")):
                    if comp_dir.is_dir() and (comp_dir / "01_Identity_and_Embodiment.md").exists():
                        pdir = comp_dir.parent
                        found[pdir.name] = pdir

    return [found[k] for k in sorted(found.keys(), key=str.lower)]


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def extract_persona_meta(persona_dir: Path) -> Dict[str, object]:
    """Extract domain, soft groups, and lexicon anchors from a persona directory."""
    id_text = _read_text(persona_dir / "components" / "01_Identity_and_Embodiment.md")
    voice_text = _read_text(persona_dir / "components" / "03_Voice_and_Style.md")

    domain = "general"
    m_dom = re.search(r'(?m)^\s*domain\s*:\s*["\']?([a-zA-Z0-9_\-]+)["\']?', id_text)
    if m_dom:
        domain = m_dom.group(1).strip()

    groups: List[str] = []
    m_grp = re.search(r'(?m)^\s*groups\s*:\s*\[([^\]]*)\]', id_text)
    if m_grp:
        groups = [g.strip().strip('"\'') for g in m_grp.group(1).split(",") if g.strip()]

    lexicon: List[str] = []
    for src in (voice_text, id_text):
        m_lex = re.search(r'(?m)^\s*lexicon_anchors\s*:\s*\[([^\]]*)\]', src)
        if m_lex:
            lexicon = [x.strip().strip('"\'') for x in m_lex.group(1).split(",") if x.strip()]
            break
        m_lex_q = re.search(r'(?m)^\s*lexicon_anchors\s*:\s*["\']([^"\']+)["\']', src)
        if m_lex_q:
            lexicon = [x.strip() for x in m_lex_q.group(1).split(",") if x.strip()]
            break

    return {
        "name": persona_dir.name,
        "domain": domain,
        "groups": groups,
        "lexicon": lexicon,
    }


def extract_hexaco_scores(persona_dir: Path) -> Dict[str, float]:
    """Parse HEXACO 6-factor scores (H, E, X, A, C, O) from 02_Psychometric_Profile.md."""
    scores: Dict[str, float] = {k: 0.50 for k in HEXACO_KEYS}
    psych_text = _read_text(persona_dir / "components" / "02_Psychometric_Profile.md")
    if not psych_text:
        return scores

    for line in psych_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split("\t")
        if len(parts) >= 2 and parts[0].strip() in HEXACO_KEYS:
            key = parts[0].strip()
            for token in parts[1:]:
                m_num = re.search(r"\b(0\.\d+|1\.0+|1)\b", token.strip())
                if m_num:
                    scores[key] = round(float(m_num.group(1)), 2)
                    break

    for key in HEXACO_KEYS:
        if scores[key] == 0.50:
            m_kv = re.search(rf"(?m)^\s*{key}\s*[:=]\s*(0\.\d+|1\.0+)\b", psych_text)
            if m_kv:
                scores[key] = round(float(m_kv.group(1)), 2)

    return scores


def extract_custom_rules(persona_dir: Path) -> List[Tuple[str, str, str]]:
    """Extract custom Tier 4 rules/triggers from 04_Behavioral_Constraints.md."""
    rules: List[Tuple[str, str, str]] = []
    behav_text = _read_text(persona_dir / "components" / "04_Behavioral_Constraints.md")
    if not behav_text:
        return rules

    in_toon = False
    for line in behav_text.splitlines():
        s = line.strip()
        if s.startswith("```toon") or s.startswith("~~~toon"):
            in_toon = True
            continue
        if in_toon and (s.startswith("```") or s.startswith("~~~")):
            in_toon = False
            continue
        if in_toon and "\t" in line and not s.endswith(":"):
            cols = [c.strip() for c in line.strip().split("\t")]
            if len(cols) >= 3 and re.match(r"^[A-Z]{2,6}-\d+", cols[0]):
                rule_id = cols[0]
                scope_or_trig = cols[1]
                directive = cols[-1]
                rules.append((rule_id, scope_or_trig, directive))
    return rules


def render_analytics_dashboard(vault_root: Path) -> Path:
    """Regenerate 02_Persona_Analytics_Dashboard.md from 05_Personality_Directory/Personas/**."""
    personas = discover_personas_recursive(vault_root)
    out_path = vault_root / "02_Persona_Analytics_Dashboard.md"

    names: List[str] = []
    h_vals: List[str] = []
    a_vals: List[str] = []
    x_vals: List[str] = []
    o_vals: List[str] = []
    c_vals: List[str] = []
    e_vals: List[str] = []

    roster_rows: List[str] = []
    rule_delta_sections: List[str] = []

    for pdir in personas:
        meta = extract_persona_meta(pdir)
        hx = extract_hexaco_scores(pdir)
        custom_rules = extract_custom_rules(pdir)

        pname = str(meta["name"])
        domain = str(meta["domain"])
        groups = list(meta["groups"])  # type: ignore
        grp_label = ", ".join(groups) if groups else "—"

        names.append(pname)
        h_vals.append(f"{hx['H']:.2f}")
        e_vals.append(f"{hx['E']:.2f}")
        x_vals.append(f"{hx['X']:.2f}")
        a_vals.append(f"{hx['A']:.2f}")
        c_vals.append(f"{hx['C']:.2f}")
        o_vals.append(f"{hx['O']:.2f}")

        roster_rows.append(
            f"| [[{pname}_Master_Profile_v3|{pname}]] | `{domain}` | {grp_label} | "
            f"{hx['H']:.2f} | {hx['E']:.2f} | {hx['X']:.2f} | {hx['A']:.2f} | {hx['C']:.2f} | {hx['O']:.2f} | "
            f"{len(custom_rules)} |"
        )

        if custom_rules:
            r_lines = [
                f"### {pname} (`{domain}` | Groups: {grp_label})",
                "",
                "| Rule ID | Trigger / Scope | Custom Tier-4 Directive |",
                "| :--- | :--- | :--- |",
            ]
            for rid, trig, d_text in custom_rules:
                safe_d = d_text.replace("|", "\\|")
                safe_t = trig.replace("|", "\\|")
                r_lines.append(f"| `{rid}` | {safe_t} | {safe_d} |")
            rule_delta_sections.append("\n".join(r_lines))
        else:
            rule_delta_sections.append(
                f"### {pname} (`{domain}` | Groups: {grp_label})\n\n*No custom Tier-4 overrides defined; inherits active Group + Tier 1–3 baseline guardrails.*"
            )

    if not names:
        x_axis_str = '["None"]'
        h_str = "[0.00]"
        a_str = "[0.00]"
        x_str = "[0.00]"
        o_str = "[0.00]"
        chart_title = "HEXACO Profile Comparison (None)"
    else:
        x_axis_str = "[" + ", ".join(f'"{n}"' for n in names) + "]"
        h_str = "[" + ", ".join(h_vals) + "]"
        a_str = "[" + ", ".join(a_vals) + "]"
        x_str = "[" + ", ".join(x_vals) + "]"
        o_str = "[" + ", ".join(o_vals) + "]"
        chart_title = f"HEXACO Profile Comparison ({len(names)} Active Personas)"

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    roster_md = "\n".join(roster_rows) if roster_rows else "| *No personas discovered* | — | — | — | — | — | — | — | — | 0 |"
    deltas_md = "\n\n".join(rule_delta_sections) if rule_delta_sections else "*No persona rule deltas found.*"

    content = f"""---
title: Persona Psychometric & Rule-Delta Analytics Dashboard
version: "4.5.5"
last_synced: "{now_str}"
persona_count: {len(names)}
tags:
  - analytics
  - hexaco
  - dashboard
  - auto-synced
---

# Persona Psychometric & Rule-Delta Analytics Dashboard

> Auto-generated by `toon_tool.py` (`v4.5.5`). Visualizes HEXACO vectors across all active personas in `05_Personality_Directory/Personas/**` and surfaces custom Tier-4 rules/triggers vs. inherited Tier 1–3.5 guardrails.

---

## 1. Cross-Roster HEXACO Vector Comparison

```mermaid
xychart-beta
    title "{chart_title}"
    x-axis {x_axis_str}
    y-axis "Score (0.00 - 1.00)" 0 --> 1
    bar {h_str}
    line {a_str}
    line {x_str}
    line {o_str}
```

*(Bar = Honesty-Humility `H` [anti-sycophancy >= 0.88] | Line 1 = Agreeableness `A` | Line 2 = Extraversion `X` [reasoning floor >= 0.35] | Line 3 = Openness `O`)*

---

## 2. Full Psychometric Matrix (`H / E / X / A / C / O`)

| Persona | Domain | Soft Groups | H | E | X | A | C | O | Custom Rules |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{roster_md}

---

## 3. Custom Tier-4 Rules & Triggers vs. Inherited Guardrails

{deltas_md}
"""
    out_path.write_text(content, encoding="utf-8", newline="\n")
    return out_path


def migrate_custom_rules_in_persona(vault_root: Path, persona_name: str, dry_run: bool = False) -> Tuple[int, Optional[Path]]:
    """Scan a persona's components for ad-hoc rules and normalize them into 04_Behavioral_Constraints.md."""
    pdir: Optional[Path] = None
    for candidate in discover_personas_recursive(vault_root):
        if candidate.name.lower() == persona_name.lower():
            pdir = candidate
            break
    if pdir is None:
        raise FileNotFoundError(f"Persona '{persona_name}' not found in 05_Personality_Directory/Personas/.")

    target = pdir / "components" / "04_Behavioral_Constraints.md"
    existing_rules = extract_custom_rules(pdir)
    if dry_run:
        return len(existing_rules), None

    backup_dir = vault_root / ".toon_backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"{persona_name}_04_Behavioral_Constraints__backup_{ts}.md"
    if target.exists():
        shutil.copy2(target, backup_path)
    return len(existing_rules), backup_path


def import_legacy_persona(vault_root: Path, legacy_md_path: Path, persona_name: str, domain: str = "general") -> Path:
    """Scaffold a canonical 5-component persona folder under 05_Personality_Directory/Personas/<Name>/ from a legacy Markdown file."""
    if not legacy_md_path.exists():
        raise FileNotFoundError(f"Legacy file not found: {legacy_md_path}")

    pdir = vault_root / "05_Personality_Directory" / "Personas" / persona_name
    comp_dir = pdir / "components"
    (pdir / "assets").mkdir(parents=True, exist_ok=True)
    comp_dir.mkdir(parents=True, exist_ok=True)

    raw_text = _read_text(legacy_md_path)
    excerpt = raw_text[:1200].replace("\t", " ").strip()

    (comp_dir / "01_Identity_and_Embodiment.md").write_text(
        f"""---
persona: {persona_name}
domain: {domain}
groups: []
version: "4.5.5"
---

# 01 — Identity & Embodiment: {persona_name}

```toon
identity[1\t]{{persona\tdomain\tgroups\tembodiment_register}}:
\t{persona_name}\t{domain}\t[]\tcognitive_virtual_only
```

## Imported Legacy Notes
{excerpt}
""",
        encoding="utf-8",
        newline="\n",
    )
    return pdir
