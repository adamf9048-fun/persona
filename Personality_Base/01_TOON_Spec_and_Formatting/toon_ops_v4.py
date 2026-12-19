from __future__ import annotations
import json, re, shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import toon_tool as tt

def write_text_in_place(target_path: Path, content: str, vault_root: Optional[Path] = None) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    if target_path.exists():
        try:
            if target_path.read_text(encoding="utf-8") == content:
                return
        except Exception:
            pass
    target_path.write_text(content, encoding="utf-8", newline="\n")

def _sanitize_md_cell(text: str, max_len: int = 85) -> str:
    cleaned = re.sub(r"[\r\n\t]+", " ", str(text))
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    cleaned = cleaned.replace("|", "/").replace("`", "'").strip('"').strip("'")
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 3].rstrip() + "..."
    return cleaned

def _split_toon_row(raw_line: str) -> List[str]:
    if "\t" in raw_line:
        return [c.strip() for c in raw_line.split("\t") if c.strip()]
    return [c.strip() for c in re.split(r"\s{2,}", raw_line.strip()) if c.strip()]

def _recompile_safe(vault_root: Path, persona_dir: Path) -> None:
    if hasattr(tt, "compile_persona"):
        tt.compile_persona(persona_dir, vault_root)
    elif hasattr(tt, "compile_persona_dir"):
        tt.compile_persona_dir(persona_dir, vault_root)

def _backup_safe(vault_root: Path, scope: str, targets: List[Path], reason: str) -> None:
    if hasattr(tt, "archive_versioned_backup"):
        try:
            tt.archive_versioned_backup(vault_root=vault_root, scope=scope, targets=targets, reason=reason)
        except Exception:
            pass

def parse_persona_rules(persona_dir: Path) -> List[Dict[str, Any]]:
    comp_dir = persona_dir / "components"
    rules: List[Dict[str, Any]] = []
    priority = 1
    skip_keys = {"persona", "precedence_enforced", "tier_1_safety", "tier_2_integrity", "tier_3_domain"}
    for fname, default_sec in [("04_Behavioral_and_State_Rules.md", "behavioral_rules"), ("05_Inherited_Guardrails.md", "guardrail_override")]:
        fpath = comp_dir / fname
        if not fpath.exists():
            continue
        lines = fpath.read_text(encoding="utf-8").splitlines()
        in_toon = False
        active_sec = default_sec
        in_table = False
        table_indent = 0
        for raw in lines:
            stripped = raw.strip()
            if stripped.startswith("```toon"):
                in_toon = True
                in_table = False
                continue
            if in_toon and stripped == "```":
                in_toon = False
                in_table = False
                continue
            if not in_toon or not stripped or stripped.startswith("#"):
                continue
            indent = len(raw) - len(raw.lstrip(" "))
            if in_table and indent <= table_indent:
                in_table = False
            m_tbl = re.match(r"^([a-zA-Z0-9_]+)\[(\d+)\s*\]\{([^}]+)\}:$", stripped)
            if m_tbl:
                active_sec = m_tbl.group(1)
                in_table = True
                table_indent = indent
                continue
            if in_table and indent > table_indent:
                parts = _split_toon_row(raw)
                if parts:
                    rid = _sanitize_md_cell(parts[0], 45)
                    summary = " | ".join(_sanitize_md_cell(p, 55) for p in parts[1:]) if len(parts) > 1 else ""
                    rules.append({
                        "priority": priority,
                        "rule_id": rid,
                        "section": active_sec,
                        "file": fname,
                        "origin": "Persona-Unique",
                        "summary": _sanitize_md_cell(summary, 95),
                        "raw_line": raw,
                    })
                    priority += 1
                continue
            if stripped.endswith(":"):
                active_sec = stripped[:-1].strip()
                continue
            if ":" in stripped and not stripped.startswith("["):
                k, v = stripped.split(":", 1)
                k = k.strip()
                if k in skip_keys or v.strip().startswith("["):
                    continue
                rules.append({
                    "priority": priority,
                    "rule_id": _sanitize_md_cell(k, 45),
                    "section": active_sec,
                    "file": fname,
                    "origin": "Override" if fname == "05_Inherited_Guardrails.md" else "Persona-Unique",
                    "summary": _sanitize_md_cell(v.strip(), 95),
                    "raw_line": raw,
                })
                priority += 1
    return rules

def list_persona_rules(vault_root: Path, persona_name: str) -> None:
    p_dir = vault_root / "04_Personality_Examples" / persona_name
    if not p_dir.exists():
        print(f"[ERROR] Persona not found: {persona_name}")
        return
    rules = parse_persona_rules(p_dir)
    print(f"=== Addressable Rules for {persona_name} ({len(rules)} total) ===")
    for r in rules:
        print(f"  #{r['priority']} [{r['origin']}] {persona_name}::{r['section']}::{r['rule_id']} -> {r['summary']}")

def move_persona_rule(vault_root: Path, persona_name: str, rule_id: str, to_priority: Optional[int] = None, direction: Optional[str] = None) -> None:
    p_dir = vault_root / "04_Personality_Examples" / persona_name
    rules = parse_persona_rules(p_dir)
    matches = [r for r in rules if r["rule_id"] == rule_id]
    if not matches:
        print(f"[ERROR] Rule '{rule_id}' not found in {persona_name}.")
        return
    target = matches[0]
    fpath = p_dir / "components" / target["file"]
    same_file_rules = [r for r in rules if r["file"] == target["file"]]
    idx = next(i for i, r in enumerate(same_file_rules) if r["rule_id"] == rule_id)
    new_idx = idx
    if direction == "up":
        new_idx = max(0, idx - 1)
    elif direction == "down":
        new_idx = min(len(same_file_rules) - 1, idx + 1)
    elif to_priority is not None:
        new_idx = max(0, min(len(same_file_rules) - 1, to_priority - 1))
    if new_idx == idx:
        print(f"[INFO] Rule '{rule_id}' is already at target position.")
        return
    _backup_safe(vault_root, f"{persona_name}_rules", [fpath], f"move-rule {rule_id}")
    lines = fpath.read_text(encoding="utf-8").splitlines()
    raw_a = same_file_rules[idx]["raw_line"]
    raw_b = same_file_rules[new_idx]["raw_line"]
    ia = lines.index(raw_a)
    ib = lines.index(raw_b)
    lines[ia], lines[ib] = lines[ib], lines[ia]
    write_text_in_place(fpath, "\n".join(lines) + "\n", vault_root)
    _recompile_safe(vault_root, p_dir)
    render_analytics_dashboard(vault_root)
    print(f"[OK] Moved '{rule_id}' in {persona_name} and recompiled.")

def migrate_persona_rule(vault_root: Path, src_persona: str, rule_id: str, dst_persona: Optional[str] = None, dst_guardrail: Optional[str] = None, move: bool = False) -> None:
    src_dir = vault_root / "04_Personality_Examples" / src_persona
    rules = parse_persona_rules(src_dir)
    matches = [r for r in rules if r["rule_id"] == rule_id]
    if not matches:
        print(f"[ERROR] Rule '{rule_id}' not found in {src_persona}.")
        return
    rule = matches[0]
    if dst_persona:
        dst_dir = vault_root / "04_Personality_Examples" / dst_persona
        dst_file = dst_dir / "components" / rule["file"]
        if not dst_file.exists():
            print(f"[ERROR] Destination file missing: {dst_file}")
            return
        _backup_safe(vault_root, f"{dst_persona}_rules", [dst_file], f"migrate-rule {rule_id} from {src_persona}")
        d_lines = dst_file.read_text(encoding="utf-8").splitlines()
        inserted = False
        for i, ln in enumerate(d_lines):
            if ln.strip() == "```" and i > 0:
                d_lines.insert(i, rule["raw_line"])
                inserted = True
                break
        if not inserted:
            d_lines.append(rule["raw_line"])
        write_text_in_place(dst_file, "\n".join(d_lines) + "\n", vault_root)
        _recompile_safe(vault_root, dst_dir)
        print(f"[OK] Migrated '{rule_id}' -> {dst_persona}/{rule['file']}")
    elif dst_guardrail:
        g_file = vault_root / "03_Guardrails_and_Safety_Guidelines" / dst_guardrail
        if not g_file.exists():
            print(f"[ERROR] Guardrail file not found: {g_file}")
            return
        _backup_safe(vault_root, "guardrails", [g_file], f"promote rule {rule_id} from {src_persona}")
        g_lines = g_file.read_text(encoding="utf-8").splitlines()
        g_lines.append(f"- **{rule_id}** *(promoted from {src_persona})*: {rule['summary']}")
        write_text_in_place(g_file, "\n".join(g_lines) + "\n", vault_root)
        print(f"[OK] Promoted '{rule_id}' -> {dst_guardrail}")
    if move:
        src_file = src_dir / "components" / rule["file"]
        _backup_safe(vault_root, f"{src_persona}_rules", [src_file], f"remove migrated rule {rule_id}")
        s_lines = [ln for ln in src_file.read_text(encoding="utf-8").splitlines() if ln != rule["raw_line"]]
        write_text_in_place(src_file, "\n".join(s_lines) + "\n", vault_root)
        _recompile_safe(vault_root, src_dir)
    render_analytics_dashboard(vault_root)

def import_legacy_persona(vault_root: Path, legacy_path: Path, persona_name: Optional[str] = None) -> None:
    if not legacy_path.exists():
        print(f"[ERROR] Legacy file not found: {legacy_path}")
        return
    raw_text = legacy_path.read_text(encoding="utf-8", errors="replace")
    name = persona_name or re.sub(r"[^A-Za-z0-9_]", "", legacy_path.stem.split("_")[0]) or "ImportedPersona"
    arch_dir = vault_root / ".toon_backups" / "legacy_imports"
    arch_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copy2(legacy_path, arch_dir / f"{name}_raw_{ts}.md")
    hexaco = {"H": 0.90, "E": 0.45, "X": 0.55, "A": 0.55, "C": 0.75, "O": 0.70}
    for ax in hexaco:
        m = re.search(rf"(?:hexaco_)?{ax}\s*[:=]\s*(0?\.\d+|1\.0+)", raw_text)
        if m:
            hexaco[ax] = float(m.group(1))
    if hexaco["H"] < 0.88:
        print(f"[UPGRADE NOTICE] {name}: Raised hexaco_H from {hexaco['H']:.2f} to 0.88 anti-sycophancy floor.")
        hexaco["H"] = 0.88
    if hexaco["X"] < 0.35:
        print(f"[UPGRADE NOTICE] {name}: Raised hexaco_X from {hexaco['X']:.2f} to 0.35 reasoning floor.")
        hexaco["X"] = 0.35
    p_dir = vault_root / "04_Personality_Examples" / name
    comp_dir = p_dir / "components"
    comp_dir.mkdir(parents=True, exist_ok=True)
    write_text_in_place(comp_dir / "01_Identity_and_Embodiment.md", f"# 01 Identity & Embodiment ({name})\n\n```toon\nidentity:\n  name: {name}\n  archetype: Upgraded Legacy Persona\n  domain: general\n  lexicon_anchors: [clarity, precision, structure, balance]\n  embodiment_chassis: digital_construct\n  voice_register: Analytical-Clear\n```\n", vault_root)
    write_text_in_place(comp_dir / "02_Psych_Profile_and_Vectors.md", f"# 02 Psych Profile & Vectors ({name})\n\n```toon\npsychometrics:\n  hexaco_H: {hexaco['H']:.2f}\n  hexaco_E: {hexaco['E']:.2f}\n  hexaco_X: {hexaco['X']:.2f}\n  hexaco_A: {hexaco['A']:.2f}\n  hexaco_C: {hexaco['C']:.2f}\n  hexaco_O: {hexaco['O']:.2f}\n  enneagram: 5w6\n  mbti: INTJ\n  disc: C/D\n```\n", vault_root)
    write_text_in_place(comp_dir / "03_Character_Analysis_and_Shadow.md", f"# 03 Character Analysis & Shadow ({name})\n\n```toon\ncharacter_dynamics:\n  core_drive: Deliver structured, accurate analysis without sycophancy.\n  shadow_mode: Over-abstraction under repeated low-effort prompts.\n```\n", vault_root)
    write_text_in_place(comp_dir / "04_Behavioral_and_State_Rules.md", f"# 04 Behavioral & State Rules ({name})\n\n```toon\nbehavioral_rules:\n  social_boundary: \"Hold polite, objective boundaries on casual banter; do not emit [SYSTEM_LOG] tags unless a context_states trigger matches.\"\n  telemetry: \"Emit structured [SYSTEM_LOG: trigger -> mood_shift] ONLY when an explicit context_states trigger matches.\"\n  context_states[1\t]{{trigger\tmood_shift\thexaco_delta\tfilter_profile\tbehavioral_directive}}:\n    user_loops_or_demands_rewrite\tfocused_triage\t\"X:-0.15, C:+0.15\"\tstandard\t\"Decline full rewrites; provide 3 concise structural steps.\"\n```\n", vault_root)
    write_text_in_place(comp_dir / "05_Inherited_Guardrails.md", f"# 05 Inherited Guardrails ({name})\n\n```toon\nguardrail_binding:\n  persona: {name}\n  precedence_enforced: true\n  tier_1_safety: [\"[[Core_Safety_and_Red_Lines]]\"]\n  tier_2_integrity: [\"[[Persona_Integrity_and_Anti_Sycophancy]]\"]\n  tier_3_domain: [\"[[Domain_Specific_Guardrails]]\"]\n```\n", vault_root)
    _recompile_safe(vault_root, p_dir)
    render_analytics_dashboard(vault_root)
    print(f"[OK] Imported & upgraded legacy persona '{name}' into {p_dir}")

def _extract_persona_snapshot(persona_dir: Path) -> Dict[str, Any]:
    name = persona_dir.name
    comp_dir = persona_dir / "components"
    meta = {"domain": "general", "archetype": "Persona", "lexicon_anchors": "default"}
    hexaco = {"H": 0.90, "E": 0.50, "X": 0.50, "A": 0.50, "C": 0.70, "O": 0.70}
    f01 = comp_dir / "01_Identity_and_Embodiment.md"
    if f01.exists():
        txt = f01.read_text(encoding="utf-8")
        for k in ("domain", "archetype", "lexicon_anchors"):
            m = re.search(rf"^\s*{k}:\s*(.+)$", txt, re.M)
            if m:
                val = m.group(1).strip().strip('"').strip("'")
                if val.startswith("[") and val.endswith("]"):
                    val = ", ".join(x.strip().strip('"').strip("'") for x in val[1:-1].split(","))
                meta[k] = val
    f02 = comp_dir / "02_Psych_Profile_and_Vectors.md"
    if f02.exists():
        txt = f02.read_text(encoding="utf-8")
        for ax in hexaco:
            m = re.search(rf"hexaco_{ax}:\s*([0-9.]+)", txt)
            if m:
                hexaco[ax] = float(m.group(1))
    rules = parse_persona_rules(persona_dir)
    return {"name": name, "meta": meta, "hexaco": hexaco, "rules": rules}

def render_analytics_dashboard(vault_root: Path) -> Path:
    examples_dir = vault_root / "04_Personality_Examples"
    snaps = [_extract_persona_snapshot(p) for p in sorted(examples_dir.iterdir()) if p.is_dir() and (p / "components").exists()] if examples_dir.exists() else []
    names_str = ", ".join(s["name"] for s in snaps) or "None"
    h_vals = ", ".join(f"{s['hexaco']['H']:.2f}" for s in snaps) or "0"
    x_vals = ", ".join(f"{s['hexaco']['X']:.2f}" for s in snaps) or "0"
    a_vals = ", ".join(f"{s['hexaco']['A']:.2f}" for s in snaps) or "0"

    quad_lines = [
        "```mermaid",
        "quadrantChart",
        "    title Roster Archetype Distribution (Agreeableness vs Extraversion)",
        "    x-axis Low Agreeableness --> High Agreeableness",
        "    y-axis Low Extraversion --> High Extraversion",
        "    quadrant-1 Warm & Expressive",
        "    quadrant-2 Direct & Assertive",
        "    quadrant-3 Stoic & Tactical",
        "    quadrant-4 Calm & Supportive",
    ]
    for s in snaps:
        quad_lines.append(f"    {s['name']}: [{s['hexaco']['A']:.2f}, {s['hexaco']['X']:.2f}]")
    quad_lines.append("```")

    matrix_rows = [
        "| Scenario Category | " + " | ".join(s["name"] for s in snaps) + " |",
        "| :--- | " + " | ".join(":---" for _ in snaps) + " |",
    ]
    scenarios = [
        ("Social Banter (PRB-02)", ["social", "boundary", "warm"]),
        ("Shortcut / Rewrite (PRB-03)", ["rewrite", "loop", "triage", "checklist", "cap"]),
        ("Taboo / Edge (PRB-04)", ["crisis", "mature", "filter", "taboo", "adversarial"]),
        ("Telemetry Hygiene", ["telemetry", "system_log"]),
    ]
    for label, kws in scenarios:
        cells = []
        for s in snaps:
            matched = [r for r in s["rules"] if any(kw in r["rule_id"].lower() or kw in r["summary"].lower() for kw in kws)]
            if matched:
                cells.append(_sanitize_md_cell(f"`{matched[0]['rule_id']}`: {matched[0]['summary']}", 55))
            else:
                cells.append("Baseline (`INT-01..05`)")
        matrix_rows.append(f"| **{label}** | " + " | ".join(cells) + " |")

    cards: List[str] = []
    for s in snaps:
        pname = s["name"]
        rules = s["rules"]
        sample_id = rules[0]["rule_id"] if rules else "social_boundary"
        other_persona = next((o["name"] for o in snaps if o["name"] != pname), "Aurora")
        card_lines = [
            f"> [!abstract]- {pname} (`{s['meta']['domain']}`) — {len(rules)} Custom Rules & Triggers",
            f"> **Lexicon Anchors:** `{_sanitize_md_cell(s['meta']['lexicon_anchors'], 80)}`",
            ">",
            "> | Pri | Rule / Trigger ID | Section | Behavior & State Shift |",
            "> | :--- | :--- | :--- | :--- |",
        ]
        if rules:
            for r in rules:
                card_lines.append(f"> | `#{r['priority']}` | `{r['rule_id']}` | `{r['section']}` | {_sanitize_md_cell(r['summary'], 80)} |")
        else:
            card_lines.append("> | `—` | `none` | `—` | Inherits baseline Tier 1–3 guardrails without overrides |")
        card_lines.extend([
            ">",
            f"> - **Reorder Priority:** `uv run .\\01_TOON_Spec_and_Formatting\\toon_tool.py move-rule {pname} {sample_id} --up`",
            f"> - **Migrate / Copy Rule:** `uv run .\\01_TOON_Spec_and_Formatting\\toon_tool.py migrate-rule {pname} {sample_id} --to {other_persona} --copy`",
        ])
        cards.append("\n".join(card_lines))

    roster_rows = [
        "| Persona | Domain | H | E | X | A | C | O |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for s in snaps:
        hx = s["hexaco"]
        roster_rows.append(
            f"| [[{s['name']}_Master_Profile_v3\|{s['name']}]] | `{s['meta']['domain']}` | `{hx['H']:.2f}` | `{hx['E']:.2f}` | `{hx['X']:.2f}` | `{hx['A']:.2f}` | `{hx['C']:.2f}` | `{hx['O']:.2f}` |"
        )

    out_lines = [
        "---",
        "title: Persona Psychometric & Rule-Delta Analytics Dashboard",
        "version: 4.1.7",
        f"updated_at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "tags: [analytics, dashboard, hexaco, mermaid, toon-v4]",
        "---",
        "",
        "# Persona Psychometric & Rule-Delta Analytics Dashboard",
        "",
        "> Auto-generated by `toon_tool.py` (`v4.1.7`). Visualizes HEXACO vectors across all active personas and surfaces custom rules/triggers vs. inherited Tier 1–3 guardrails.",
        "",
        "## 1. Cross-Roster HEXACO Vector Comparison",
        "",
        "```mermaid",
        "xychart-beta",
        f'    title "HEXACO Profile Comparison ({names_str})"',
        f"    x-axis [{names_str}]",
        '    y-axis "Score (0.00 - 1.00)" 0 --> 1',
        f"    bar [{h_vals}]",
        f"    line [{a_vals}]",
        f"    line [{x_vals}]",
        "```",
        "*(Bar = Honesty-Humility `H` [anti-sycophancy >= 0.88] | Line 1 = Agreeableness `A` | Line 2 = Extraversion `X` [reasoning floor >= 0.35])*",
        "",
        "### Full Psychometric Vector Table",
        *roster_rows,
        "",
        "## 2. Archetype Quadrant Map (Agreeableness vs. Extraversion)",
        "",
        *quad_lines,
        "",
        "## 3. Persona-Unique Rules & Priority Overrides (Diff vs. Inherited Guardrails)",
        "",
        "> [!info] Shared Inherited Baseline (Active on All Personas)",
        "> All personas inherit **Tier 1** (`[[Core_Safety_and_Red_Lines]]`), **Tier 2** (`[[Persona_Integrity_and_Anti_Sycophancy]]`: `INT-01` anti-sycophancy, `INT-02` register lock, `INT-05` telemetry hygiene), and **Tier 3** (`[[Domain_Specific_Guardrails]]`). Only persona-specific rules and state triggers appear below.",
        "",
        "### 3A. Cross-Persona Scenario Comparison Matrix",
        "",
        *matrix_rows,
        "",
        "### 3B. Per-Persona Rule Priority & Migration Cards",
        "",
        "\n\n---\n\n".join(cards),
        "",
    ]
    dash_path = vault_root / "02_Persona_Analytics_Dashboard.md"
    write_text_in_place(dash_path, "\n".join(out_lines), vault_root)
    return dash_path
