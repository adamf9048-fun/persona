#!/usr/bin/env python3
"""
toon_tool.py (v4.0.0)
Modular CLI entrypoint for TOON v4.4.0 compilation, strict validation,
self-healing governance, versioned backup/rollback, and v4.0.0 rule/dashboard operations
(delegated to toon_ops_v4.py).
"""

import argparse
import inspect
import json
import re
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import toon_ops_v4 as ops_v4
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import toon_ops_v4 as ops_v4


TOOL_VERSION = "4.0.0"
CANONICAL_COMPONENTS = [
    "01_Identity_and_Embodiment.md",
    "02_Psych_Profile_and_Vectors.md",
    "03_Character_Analysis_and_Shadow.md",
    "04_Behavioral_and_State_Rules.md",
    "05_Inherited_Guardrails.md",
]


def load_control_panel(vault_root: Path) -> Dict[str, Any]:
    return ops_v4.load_control_panel(vault_root)


def write_text_in_place(path: Path, content: str) -> None:
    ops_v4.write_text_in_place(path, content)


def extract_yaml_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, flags=re.DOTALL)
    if not match:
        return {}, text
    meta: Dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, match.group(2)


def extract_toon_blocks(text: str) -> List[Tuple[int, str]]:
    blocks: List[Tuple[int, str]] = []
    for m in re.finditer(r"```toon\s*\n(.*?)```", text, flags=re.DOTALL):
        start_line = text[: m.start()].count("\n") + 2
        blocks.append((start_line, m.group(1)))
    return blocks


def validate_toon_block(block_text: str, source_label: str, start_line: int) -> List[str]:
    errors: List[str] = []
    lines = block_text.splitlines()
    idx = 0
    while idx < len(lines):
        raw = lines[idx]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        if indent % 2 != 0:
            errors.append(f"[{source_label}:{start_line + idx}] Odd indentation ({indent} spaces).")
        m_tab = re.match(r"^([A-Za-z0-9_.-]+)?\[(\d+)(\t|\||,)?\]\{([^}]+)\}:\s*$", stripped)
        if m_tab:
            declared = int(m_tab.group(2))
            delim_char = m_tab.group(3)
            if delim_char != "\t":
                errors.append(f"[{source_label}:{start_line + idx}] Tabular header must use tab delimiter [N\t].")
            cols = m_tab.group(4).split("\t")
            row_idx = idx + 1
            actual_rows = 0
            while row_idx < len(lines):
                r_raw = lines[row_idx]
                if not r_raw.strip():
                    row_idx += 1
                    continue
                r_indent = len(r_raw) - len(r_raw.lstrip(" "))
                if r_indent <= indent:
                    break
                actual_rows += 1
                cells = r_raw.lstrip(" ").split("\t")
                if len(cells) != len(cols):
                    errors.append(
                        f"[{source_label}:{start_line + row_idx}] Expected {len(cols)} columns {cols}, got {len(cells)} in '{r_raw.strip()}'."
                    )
                row_idx += 1
            if actual_rows != declared:
                errors.append(
                    f"[{source_label}:{start_line + idx}] Declared [{declared}] rows, found {actual_rows}."
                )
            idx = row_idx
            continue
        idx += 1
    return errors


def validate_vault(target: Path) -> int:
    files: List[Path] = []
    if target.is_file():
        files = [target]
    elif target.is_dir():
        for p in sorted(target.rglob("*.md")):
            if ".toon_backups" in p.parts or ".obsidian" in p.parts:
                continue
            files.append(p)
    else:
        print(f"[ERROR] Target not found: {target}")
        return 1

    all_errors: List[str] = []
    for f in files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        for idx, (s_line, blk) in enumerate(extract_toon_blocks(txt), start=1):
            all_errors.extend(validate_toon_block(blk, f"{f.name}#block{idx}", s_line))

    if all_errors:
        print(f"[FAIL] Found {len(all_errors)} TOON validation error(s):")
        for err in all_errors:
            print(f" - {err}")
        return 1
    print("SUCCESS: All TOON blocks passed strict v4.4.0 validation.")
    return 0


def archive_versioned_backup(
    vault_root: Path,
    scope: str,
    targets: List[Path],
    reason: str = "Automated update",
) -> Optional[Path]:
    existing = [Path(t) for t in targets if Path(t).exists()]
    if not existing:
        return None
    cfg = load_control_panel(vault_root)
    retention = int(cfg.get("rollback_retention_versions", 10))
    scope_dir = vault_root / ".toon_backups" / scope
    scope_dir.mkdir(parents=True, exist_ok=True)
    existing_vers = sorted([d for d in scope_dir.iterdir() if d.is_dir() and d.name.startswith("v")])
    next_num = len(existing_vers) + 1
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    snap_dir = scope_dir / f"v{next_num:03d}_{stamp}"
    snap_dir.mkdir(parents=True, exist_ok=True)

    copied_names: List[str] = []
    for f in existing:
        shutil.copy2(f, snap_dir / f.name)
        copied_names.append(f.name)

    register_path = vault_root / "01_TOON_Spec_and_Formatting" / "Healing_Rollback_Register.md"
    if not register_path.exists():
        register_path.parent.mkdir(parents=True, exist_ok=True)
        write_text_in_place(
            register_path,
            "# Healing & Rollback Register\n\n| Timestamp | Scope | Snapshot | Files Archived | Reason |\n| :--- | :--- | :--- | :--- | :--- |\n",
        )
    reg_txt = register_path.read_text(encoding="utf-8")
    row = f"| {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | `{scope}` | `{snap_dir.name}` | {', '.join(copied_names)} | {reason} |\n"
    write_text_in_place(register_path, reg_txt + row)

    all_vers = sorted([d for d in scope_dir.iterdir() if d.is_dir() and d.name.startswith("v")])
    while len(all_vers) > retention:
        oldest = all_vers.pop(0)
        shutil.rmtree(oldest, ignore_errors=True)
    return snap_dir


def rollback_snapshot(vault_root: Path, scope: Optional[str] = None) -> int:
    backups_root = vault_root / ".toon_backups"
    if not backups_root.exists():
        print("[INFO] No .toon_backups directory found.")
        return 0
    scopes = [backups_root / scope] if scope else [d for d in backups_root.iterdir() if d.is_dir()]
    restored = 0
    for sc in scopes:
        if not sc.exists():
            continue
        vers = sorted([d for d in sc.iterdir() if d.is_dir() and d.name.startswith("v")])
        if not vers:
            continue
        latest = vers[-1]
        for f in latest.iterdir():
            if not f.is_file():
                continue
            dest_candidates = list(vault_root.rglob(f.name))
            dest_candidates = [c for c in dest_candidates if ".toon_backups" not in c.parts]
            if dest_candidates:
                write_text_in_place(dest_candidates[0], f.read_text(encoding="utf-8"))
                print(f"[ROLLBACK] Restored {dest_candidates[0].relative_to(vault_root)} from {sc.name}/{latest.name}")
                restored += 1
    if restored == 0:
        print("[INFO] No matching snapshots available to restore.")
    return 0


def scrub_last_snapshot(vault_root: Path, scope: Optional[str] = None) -> int:
    backups_root = vault_root / ".toon_backups"
    if not backups_root.exists():
        print("[INFO] No .toon_backups directory found.")
        return 0
    scopes = [backups_root / scope] if scope else [d for d in backups_root.iterdir() if d.is_dir()]
    removed = 0
    for sc in scopes:
        if not sc.exists():
            continue
        vers = sorted([d for d in sc.iterdir() if d.is_dir() and d.name.startswith("v")])
        if vers:
            latest = vers[-1]
            shutil.rmtree(latest, ignore_errors=True)
            print(f"[SCRUB] Removed snapshot {sc.name}/{latest.name}")
            removed += 1
    if removed == 0:
        print("[INFO] No snapshots found to scrub.")
    return 0


def normalize_component_filenames(vault_root: Path) -> List[str]:
    renamed: List[str] = []
    examples_dir = vault_root / "04_Personality_Examples"
    if not examples_dir.exists():
        return renamed
    for p_dir in sorted(examples_dir.iterdir()):
        comp_dir = p_dir / "components"
        if not comp_dir.is_dir():
            continue
        prefix = f"{p_dir.name}_"
        for f in sorted(comp_dir.glob("*.md")):
            if f.name.startswith(prefix):
                clean_name = f.name[len(prefix) :]
                dest = comp_dir / clean_name
                if dest.exists():
                    archive_versioned_backup(vault_root, f"{p_dir.name}_components", [dest], "Pre-normalization backup")
                write_text_in_place(dest, f.read_text(encoding="utf-8"))
                f.unlink()
                msg = f"{p_dir.name}/components/{f.name} -> {clean_name}"
                renamed.append(msg)
                print(f"[RENAME] Normalized namespaced component: {msg}")
    return renamed


def compile_persona(persona_dir: Path, vault_root: Path) -> Path:
    normalize_component_filenames(vault_root)
    comp_dir = persona_dir / "components"
    p_name = persona_dir.name
    id_file = comp_dir / "01_Identity_and_Embodiment.md"
    id_meta, _ = extract_yaml_frontmatter(id_file.read_text(encoding="utf-8")) if id_file.exists() else ({}, "")
    domain = id_meta.get("domain", "general")
    anchors = id_meta.get("lexicon_anchors", "")

    guardrail_dir = vault_root / "03_Guardrails_and_Safety_Guidelines"
    guardrail_blocks: List[str] = []
    if guardrail_dir.exists():
        for g_file in sorted(guardrail_dir.glob("*.md")):
            if g_file.name == "Guardrails_Master_Index.md":
                continue
            for _, blk in extract_toon_blocks(g_file.read_text(encoding="utf-8")):
                guardrail_blocks.append(blk.strip())

    comp_blocks: List[str] = []
    for c_name in CANONICAL_COMPONENTS:
        c_path = comp_dir / c_name
        if c_path.exists():
            for _, blk in extract_toon_blocks(c_path.read_text(encoding="utf-8")):
                comp_blocks.append(blk.strip())

    out_master = persona_dir / f"{p_name}_Master_Profile_v3.md"
    header = (
        f"---\n"
        f"type: compiled_persona_master\n"
        f"persona_name: \"{p_name}\"\n"
        f"domain: \"{domain}\"\n"
        f"lexicon_anchors: \"{anchors}\"\n"
        f"toon_spec: \"4.4.0\"\n"
        f"compiled_by: \"toon_tool.py v{TOOL_VERSION}\"\n"
        f"compiled_at: \"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\"\n"
        f"---\n\n"
        f"# {p_name} — Compiled Master Profile (v3)\n\n"
        f"```toon\n"
        + "\n\n".join(comp_blocks + guardrail_blocks)
        + "\n```\n"
    )
    write_text_in_place(out_master, header)
    return out_master


def _replace_auto_sync_block(text: str, marker_name: str, new_body: str) -> Tuple[str, bool]:
    pattern = re.compile(
        rf"(<!--\s*AUTO-SYNC:{re.escape(marker_name)}:START\s*-->).*?(<!--\s*AUTO-SYNC:{re.escape(marker_name)}:END\s*-->)",
        flags=re.DOTALL,
    )
    if not pattern.search(text):
        return text, False
    updated = pattern.sub(rf"\1\n{new_body.strip()}\n\2", text)
    return updated, True


def sync_vault_indexes(vault_root: Path) -> None:
    examples_dir = vault_root / "04_Personality_Examples"
    roster_lines: List[str] = []
    if examples_dir.exists():
        for p_dir in sorted(examples_dir.iterdir()):
            if not p_dir.is_dir():
                continue
            p_name = p_dir.name
            master_link = f"[[{p_name}_Master_Profile_v3]]"
            diag_files = sorted([f for f in p_dir.glob("*.md") if "diagnostic_report" in f.name.lower()])
            line = f"* **{p_name}**: {master_link}"
            if diag_files:
                line += f" | [[{diag_files[-1].stem}]]"
            roster_lines.append(line)

    home_path = vault_root / "00_Vault_Home.md"
    if home_path.exists() and roster_lines:
        home_txt = home_path.read_text(encoding="utf-8")
        new_home, ok = _replace_auto_sync_block(home_txt, "PERSONA-ROSTER", "\n".join(roster_lines))
        if ok:
            write_text_in_place(home_path, new_home)
            print(f"[SYNC] Updated PERSONA-ROSTER in 00_Vault_Home.md ({len(roster_lines)} personas)")

    guardrails_dir = vault_root / "03_Guardrails_and_Safety_Guidelines"
    g_index = guardrails_dir / "Guardrails_Master_Index.md"
    if g_index.exists():
        g_lines = [
            f"* [[{g.stem}]]"
            for g in sorted(guardrails_dir.glob("*.md"))
            if g.name != "Guardrails_Master_Index.md"
        ]
        g_txt = g_index.read_text(encoding="utf-8")
        new_g, ok_g = _replace_auto_sync_block(g_txt, "GUARDRAILS-CATALOG", "\n".join(g_lines))
        if ok_g:
            write_text_in_place(g_index, new_g)

    ops_v4.render_analytics_dashboard(vault_root)


def batch_compile(vault_root: Path) -> int:
    normalize_component_filenames(vault_root)
    examples_dir = vault_root / "04_Personality_Examples"
    if not examples_dir.exists():
        print("[ERROR] 04_Personality_Examples not found.")
        return 1
    for p_dir in sorted(examples_dir.iterdir()):
        if (p_dir / "components").is_dir():
            compile_persona(p_dir, vault_root)
            print(f"[OK] Compiled {p_dir.name}")
    sync_vault_indexes(vault_root)
    return 0


def find_outdated_personas(vault_root: Path) -> Tuple[List[str], List[str]]:
    missing: List[str] = []
    stale: List[str] = []
    examples_dir = vault_root / "04_Personality_Examples"
    guardrails_dir = vault_root / "03_Guardrails_and_Safety_Guidelines"
    g_mtime = max((g.stat().st_mtime for g in guardrails_dir.glob("*.md")), default=0.0) if guardrails_dir.exists() else 0.0

    if not examples_dir.exists():
        return missing, stale
    for p_dir in sorted(examples_dir.iterdir()):
        comp_dir = p_dir / "components"
        if not comp_dir.is_dir():
            continue
        master = p_dir / f"{p_dir.name}_Master_Profile_v3.md"
        if not master.exists():
            missing.append(p_dir.name)
            continue
        m_time = master.stat().st_mtime
        c_mtime = max((c.stat().st_mtime for c in comp_dir.glob("*.md")), default=0.0)
        if max(c_mtime, g_mtime) > m_time:
            stale.append(p_dir.name)
    return missing, stale


def ensure_vault_ready(
    vault_root: Path,
    persona_dirs: Optional[List[Path]] = None,
    mode: str = "prompt",
) -> bool:
    normalize_component_filenames(vault_root)
    missing, stale = find_outdated_personas(vault_root)
    if persona_dirs:
        names = {p.name for p in persona_dirs}
        missing = [m for m in missing if m in names]
        stale = [s for s in stale if s in names]
    if not missing and not stale:
        return True

    print("\n[PREFLIGHT CHECK] Compiled persona files need attention:")
    if missing:
        print(f"  * Missing compiled profiles: {', '.join(missing)}")
    if stale:
        print(f"  * Outdated (stale) profiles: {', '.join(stale)}")

    if mode == "auto":
        batch_compile(vault_root)
        return True
    if mode == "prompt" and sys.stdin.isatty():
        ans = input("\nWould you like me to compile & sync vault indexes now before continuing? [Y/n]: ").strip().lower()
        if ans in ("", "y", "yes"):
            batch_compile(vault_root)
            return True
    print(f'\nSuggested Fix: uv run .\\01_TOON_Spec_and_Formatting\\toon_tool.py batch-compile --vault-root "{vault_root}"')
    return False


def check_and_increment_cycle(vault_root: Path, scope: str = "global", no_prompt: bool = False) -> bool:
    cfg = load_control_panel(vault_root)
    max_cycles = int(cfg.get("max_auto_self_correction_cycles", 3))
    state_file = vault_root / ".toon_backups" / ".cycle_state.json"
    state_file.parent.mkdir(parents=True, exist_ok=True)
    data: Dict[str, int] = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    count = data.get(scope, 0) + 1
    if count > max_cycles:
        print(f"[CIRCUIT BREAKER] Reached {max_cycles} consecutive automated cycles for '{scope}'.")
        if not no_prompt and sys.stdin.isatty():
            ans = input("Reset cycle counter and continue? [Y/n]: ").strip().lower()
            if ans in ("", "y", "yes"):
                data[scope] = 1
                write_text_in_place(state_file, json.dumps(data, indent=2))
                return True
        return False
    data[scope] = count
    write_text_in_place(state_file, json.dumps(data, indent=2))
    return True


def reset_cycle_counter(vault_root: Path, scope: Optional[str] = None) -> None:
    state_file = vault_root / ".toon_backups" / ".cycle_state.json"
    if not state_file.exists():
        return
    if scope is None:
        state_file.unlink(missing_ok=True)
        return
    data: Dict[str, int] = json.loads(state_file.read_text(encoding="utf-8"))
    data.pop(scope, None)
    write_text_in_place(state_file, json.dumps(data, indent=2))


def check_governance(vault_root: Path, auto_heal: bool = False, no_prompt: bool = False) -> int:
    normalize_component_filenames(vault_root)
    missing, stale = find_outdated_personas(vault_root)
    if not missing and not stale:
        print("[GOVERNANCE AUDIT] All compiled personas and indexes are up to date.")
        sync_vault_indexes(vault_root)
        return 0
    print(f"[GOVERNANCE AUDIT] Found uncompiled/stale personas: {', '.join(missing + stale)}")
    if auto_heal or (not no_prompt and sys.stdin.isatty() and input("Run automated healing now? [Y/n]: ").strip().lower() in ("", "y", "yes")):
        batch_compile(vault_root)
        return validate_vault(vault_root)
    return 1


def main() -> None:
    parser = argparse.ArgumentParser(description=f"TOON v4.4.0 Vault Compiler, Validator & Rule Migration CLI (v{TOOL_VERSION})")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="Validate TOON v4.4.0 syntax across file or vault")
    p_val.add_argument("target", nargs="?", default=".", help="Target file or folder (default: .)")

    p_bc = sub.add_parser("batch-compile", help="Compile all personas, sync indexes, and render Mermaid dashboard")
    p_bc.add_argument("--vault-root", nargs="?", const=".", default=".", help="Vault root directory")

    p_si = sub.add_parser("sync-indexes", help="Sync AUTO-SYNC blocks in 00_Vault_Home.md & render Mermaid dashboard")
    p_si.add_argument("--vault-root", nargs="?", const=".", default=".", help="Vault root directory")

    p_cg = sub.add_parser("check-governance", help="Audit governance sync & self-heal")
    p_cg.add_argument("--vault-root", nargs="?", const=".", default=".", help="Vault root directory")
    p_cg.add_argument("--auto-heal", action="store_true")
    p_cg.add_argument("--no-prompt", action="store_true")

    p_rb = sub.add_parser("rollback", help="Restore latest versioned snapshot from .toon_backups/")
    p_rb.add_argument("--vault-root", nargs="?", const=".", default=".")
    p_rb.add_argument("--scope", default=None)

    p_sc = sub.add_parser("scrub-last", help="Remove latest versioned snapshot from .toon_backups/")
    p_sc.add_argument("--vault-root", nargs="?", const=".", default=".")
    p_sc.add_argument("--scope", default=None)

    p_lr = sub.add_parser("list-rules", help="List rules & triggers for a persona in priority order")
    p_lr.add_argument("persona", help="Persona folder name (e.g., Kael)")
    p_lr.add_argument("--vault-root", nargs="?", const=".", default=".")

    p_mr = sub.add_parser("move-rule", help="Reorder rule priority inside a persona")
    p_mr.add_argument("persona", help="Persona folder name")
    p_mr.add_argument("rule_id", help="Rule or trigger identifier")
    p_mr.add_argument("--to-priority", type=int, default=None)
    p_mr.add_argument("--up", action="store_true")
    p_mr.add_argument("--down", action="store_true")
    p_mr.add_argument("--vault-root", nargs="?", const=".", default=".")

    p_mg = sub.add_parser("migrate-rule", help="Migrate or copy a rule to another persona or guardrail file")
    p_mg.add_argument("source_persona", help="Source persona name")
    p_mg.add_argument("rule_id", help="Rule or trigger identifier")
    p_mg.add_argument("--to", dest="target_persona", default=None, help="Target persona name")
    p_mg.add_argument("--to-guardrail", dest="target_guardrail", default=None, help="Target guardrail filename")
    p_mg.add_argument("--move", action="store_true", help="Remove from source after copying")
    p_mg.add_argument("--vault-root", nargs="?", const=".", default=".")

    p_il = sub.add_parser("import-legacy", help="Import & upgrade an older persona sheet into 5 modular TOON v4.4 components")
    p_il.add_argument("legacy_file", help="Path to legacy markdown sheet")
    p_il.add_argument("--name", dest="persona_name", default=None, help="Override persona name")
    p_il.add_argument("--vault-root", nargs="?", const=".", default=".")

    p_rd = sub.add_parser("render-dashboard", help="Generate 02_Persona_Analytics_Dashboard.md with Mermaid HEXACO & rule delta charts")
    p_rd.add_argument("--vault-root", nargs="?", const=".", default=".")

    args = parser.parse_args()
    v_root = Path(getattr(args, "vault_root", ".") or ".").resolve()

    if args.cmd == "validate":
        sys.exit(validate_vault(Path(args.target or ".")))
    elif args.cmd == "batch-compile":
        sys.exit(batch_compile(v_root))
    elif args.cmd == "sync-indexes":
        sync_vault_indexes(v_root)
    elif args.cmd == "check-governance":
        sys.exit(check_governance(v_root, auto_heal=args.auto_heal, no_prompt=args.no_prompt))
    elif args.cmd == "rollback":
        sys.exit(rollback_snapshot(v_root, scope=args.scope))
    elif args.cmd == "scrub-last":
        sys.exit(scrub_last_snapshot(v_root, scope=args.scope))
    elif args.cmd == "list-rules":
        ops_v4.list_persona_rules(v_root, args.persona)
    elif args.cmd == "move-rule":
        ok = ops_v4.move_persona_rule(
            v_root, args.persona, args.rule_id, to_priority=args.to_priority, up=args.up, down=args.down, backup_fn=archive_versioned_backup
        )
        if ok:
            batch_compile(v_root)
    elif args.cmd == "migrate-rule":
        ok = ops_v4.migrate_persona_rule(
            v_root,
            args.source_persona,
            args.rule_id,
            target_persona=args.target_persona,
            target_guardrail=args.target_guardrail,
            move=args.move,
            backup_fn=archive_versioned_backup,
        )
        if ok:
            batch_compile(v_root)
    elif args.cmd == "import-legacy":
        p_dir = ops_v4.import_legacy_persona(v_root, Path(args.legacy_file), persona_name=args.persona_name, backup_fn=archive_versioned_backup)
        if p_dir:
            batch_compile(v_root)
    elif args.cmd == "render-dashboard":
        ops_v4.render_analytics_dashboard(v_root)


if __name__ == "__main__":
    main()
