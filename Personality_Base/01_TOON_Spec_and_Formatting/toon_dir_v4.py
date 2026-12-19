"""
toon_dir_v4.py (v4.5.0)
Recursive Persona Discovery (05_Personality_Directory/Personas/**),
Soft Group Linking, and Bidirectional Group Template Roster Sync.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import toon_assets_v4 as assets_v4


def get_directory_paths(vault_root: Path) -> Tuple[Path, Path, Path]:
    dir_root = vault_root / "05_Personality_Directory"
    personas_root = dir_root / "Personas"
    groups_root = dir_root / "Groups"
    return dir_root, personas_root, groups_root


def _parse_frontmatter_and_body(text: str) -> Tuple[Dict[str, object], str]:
    meta: Dict[str, object] = {}
    if not text.startswith("---"):
        return meta, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return meta, text
    fm_block, body = parts[1], parts[2]
    current_key: Optional[str] = None
    for raw_line in fm_block.splitlines():
        line = raw_line.rstrip()
        if not line.strip() or line.strip().startswith("#"):
            continue
        if re.match(r"^\s+-\s+", line) and current_key:
            item = re.sub(r"^\s+-\s+", "", line).strip().strip('"\'')
            existing = meta.get(current_key)
            if isinstance(existing, list):
                existing.append(item)
            else:
                meta[current_key] = [item]
            continue
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if m:
            key, val = m.group(1).strip(), m.group(2).strip()
            current_key = key
            if val.startswith("[") and val.endswith("]"):
                inner = val[1:-1].strip()
                meta[key] = [
                    x.strip().strip('"\'') for x in inner.split(",") if x.strip()
                ]
            elif val == "":
                meta[key] = []
            else:
                meta[key] = val.strip('"\'')
    return meta, body


def extract_persona_meta(persona_dir: Path) -> Dict[str, object]:
    """Read metadata from 01_Identity_and_Embodiment.md (or Master Profile fallback)."""
    comp_id = persona_dir / "components" / "01_Identity_and_Embodiment.md"
    master_md = persona_dir / f"{persona_dir.name}_Master_Profile_v3.md"
    target = comp_id if comp_id.exists() else master_md
    meta: Dict[str, object] = {
        "persona": persona_dir.name,
        "domain": "general",
        "groups": [],
        "role": "Persona",
        "lexicon_anchors": [],
    }
    if not target.exists():
        return meta
    text = target.read_text(encoding="utf-8", errors="replace")
    fm, body = _parse_frontmatter_and_body(text)
    if fm.get("persona"):
        meta["persona"] = str(fm["persona"])
    if fm.get("domain"):
        meta["domain"] = str(fm["domain"])
    if isinstance(fm.get("groups"), list):
        meta["groups"] = [str(g).strip() for g in fm["groups"] if str(g).strip()]
    elif isinstance(fm.get("groups"), str) and fm["groups"]:
        meta["groups"] = [x.strip() for x in str(fm["groups"]).split(",") if x.strip()]
    if fm.get("role"):
        meta["role"] = str(fm["role"])
    if isinstance(fm.get("lexicon_anchors"), list):
        meta["lexicon_anchors"] = fm["lexicon_anchors"]

    if meta["domain"] == "general":
        m_dom = re.search(r"\bdomain\s*:\s*([A-Za-z0-9_-]+)", body)
        if m_dom:
            meta["domain"] = m_dom.group(1).strip()

    if not meta["groups"]:
        m_grp = re.search(r"\bgroups\s*:\s*\[([^\]]*)\]", body)
        if m_grp:
            meta["groups"] = [
                x.strip().strip('"\'') for x in m_grp.group(1).split(",") if x.strip()
            ]
    return meta


def discover_all_personas(vault_root: Path) -> List[Path]:
    """
    Recursively discover all persona folders under 05_Personality_Directory/Personas/**
    (plus legacy 04_Personality_Examples/ if migrate-directory has not run yet).
    """
    _, personas_root, _ = get_directory_paths(vault_root)
    found: Dict[str, Path] = {}

    if personas_root.exists():
        for comp_dir in sorted(personas_root.rglob("components")):
            if ".toon_backups" in comp_dir.parts:
                continue
            if comp_dir.is_dir():
                p_dir = comp_dir.parent
                found[p_dir.name] = p_dir

    legacy_ex = vault_root / "04_Personality_Examples"
    if legacy_ex.exists():
        for comp_dir in sorted(legacy_ex.rglob("components")):
            if ".toon_backups" in comp_dir.parts:
                continue
            if comp_dir.is_dir():
                p_dir = comp_dir.parent
                found.setdefault(p_dir.name, p_dir)

    return [found[k] for k in sorted(found.keys(), key=str.lower)]


def discover_all_groups(vault_root: Path) -> List[Path]:
    _, _, groups_root = get_directory_paths(vault_root)
    if not groups_root.exists():
        return []
    groups = [
        d for d in sorted(groups_root.iterdir(), key=lambda p: p.name.lower())
        if d.is_dir() and not d.name.startswith(".")
    ]
    return groups


def _rel_obsidian_folder(vault_root: Path, p_dir: Path) -> str:
    try:
        return p_dir.relative_to(vault_root).as_posix()
    except ValueError:
        return p_dir.name


def _sync_single_group_template(
    vault_root: Path,
    group_dir: Path,
    members: List[Tuple[Dict[str, object], Path, int]],
) -> None:
    """
    Auto-append <!-- AUTO-SYNC:GROUP-MEMBERS --> if missing and populate the
    soft-linked member table inside _Group_Template_and_Rules.md.
    """
    tpl_path = group_dir / "_Group_Template_and_Rules.md"
    if not tpl_path.exists():
        return

    rows = [
        "| Persona | Priority Rank | All Active Groups | Domain | Master Profile | Diagnostic Report |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    if not members:
        rows.append("| *(No linked members yet — run `assign-group <Persona> " + group_dir.name + "`)* | — | — | — | — | — |")
    else:
        for meta, p_dir, rank_idx in members:
            name = str(meta.get("persona", p_dir.name))
            rank_label = "Primary (1)" if rank_idx == 0 else f"Secondary ({rank_idx + 1})"
            all_grps = ", ".join(f"`{g}`" for g in meta.get("groups", [])) or "—"
            domain = f"`{meta.get('domain', 'general')}`"
            master_link = f"[[{name}_Master_Profile_v3|{name}]]"
            diag_file = p_dir / f"{name}_Diagnostic_Report_v3.md"
            diag_link = f"[[{name}_Diagnostic_Report_v3|Report]]" if diag_file.exists() else "—"
            rows.append(
                f"| **{name}** | {rank_label} | {all_grps} | {domain} | {master_link} | {diag_link} |"
            )

    block = (
        "<!-- AUTO-SYNC:GROUP-MEMBERS:START -->\n"
        + "\n".join(rows)
        + "\n<!-- AUTO-SYNC:GROUP-MEMBERS:END -->"
    )

    content = tpl_path.read_text(encoding="utf-8", errors="replace")
    pattern = re.compile(
        r"<!-- AUTO-SYNC:GROUP-MEMBERS:START -->.*?<!-- AUTO-SYNC:GROUP-MEMBERS:END -->",
        re.DOTALL,
    )
    if pattern.search(content):
        updated = pattern.sub(block, content)
    else:
        updated = (
            content.rstrip()
            + "\n\n## Linked Group Members\n"
            + block
            + "\n"
        )

    if updated != content:
        assets_v4.write_text_in_place(tpl_path, updated)


def sync_directory_sheets(vault_root: Path) -> Tuple[int, int]:
    """
    Synchronize:
      1. 05_Personality_Directory/00_Master_Persona_Directory.md
      2. 05_Personality_Directory/01_Group_Index_and_Roster.md
      3. Each group's _Group_Template_and_Rules.md (<!-- AUTO-SYNC:GROUP-MEMBERS -->)
      4. Each group's _Group_Asset_Manifest.md
    """
    dir_root, personas_root, groups_root = get_directory_paths(vault_root)
    dir_root.mkdir(parents=True, exist_ok=True)
    personas_root.mkdir(parents=True, exist_ok=True)
    groups_root.mkdir(parents=True, exist_ok=True)

    persona_dirs = discover_all_personas(vault_root)
    group_dirs = discover_all_groups(vault_root)

    group_members_map: Dict[str, List[Tuple[Dict[str, object], Path, int]]] = {
        g.name: [] for g in group_dirs
    }

    master_rows = [
        "| Persona | Folder Path | Primary Group | All Linked Groups | Domain | Master Profile | Diagnostic Report |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]

    for p_dir in persona_dirs:
        meta = extract_persona_meta(p_dir)
        name = str(meta.get("persona", p_dir.name))
        groups = [str(g) for g in meta.get("groups", [])]
        primary_grp = f"`{groups[0]}`" if groups else "*(Unassigned)*"
        all_grps = ", ".join(f"`{g}`" for g in groups) if groups else "—"
        domain = f"`{meta.get('domain', 'general')}`"
        rel_folder = f"`{_rel_obsidian_folder(vault_root, p_dir)}`"
        master_link = f"[[{name}_Master_Profile_v3|{name}]]"
        diag_file = p_dir / f"{name}_Diagnostic_Report_v3.md"
        diag_link = f"[[{name}_Diagnostic_Report_v3|Report]]" if diag_file.exists() else "—"

        master_rows.append(
            f"| **{name}** | {rel_folder} | {primary_grp} | {all_grps} | {domain} | {master_link} | {diag_link} |"
        )

        for idx, grp_name in enumerate(groups):
            group_members_map.setdefault(grp_name, []).append((meta, p_dir, idx))

    if not persona_dirs:
        master_rows.append("| *(No personas discovered yet)* | — | — | — | — | — | — |")

    master_doc = dir_root / "00_Master_Persona_Directory.md"
    master_content = (
        "---\n"
        "title: \"Master Persona Directory\"\n"
        "version: \"4.5.0\"\n"
        "tags:\n"
        "  - directory-hub\n"
        "  - persona-roster\n"
        "---\n\n"
        "# Master Persona Directory (`05_Personality_Directory`)\n\n"
        "> **Canonical Storage (`v4.5.0`):** Every persona resides in its own dedicated folder under `05_Personality_Directory/Personas/` (supporting nested category folders). Group memberships are soft-linked via `groups: [...]` metadata.\n\n"
        "<!-- AUTO-SYNC:MASTER-DIRECTORY:START -->\n"
        + "\n".join(master_rows)
        + "\n<!-- AUTO-SYNC:MASTER-DIRECTORY:END -->\n"
    )
    assets_v4.write_text_in_place(master_doc, master_content)

    group_rows = [
        "| Group Name | Group Rules Template | Shared Assets Manifest | Linked Member Count | Soft-Linked Members (Priority Order) |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for g_dir in group_dirs:
        g_name = g_dir.name
        assets_v4.sync_group_asset_manifest(g_dir)
        members = group_members_map.get(g_name, [])
        _sync_single_group_template(vault_root, g_dir, members)
        tpl_link = f"[[{g_dir.relative_to(vault_root).as_posix()}/_Group_Template_and_Rules|{g_name} Rules]]"
        ast_link = f"[[{g_dir.relative_to(vault_root).as_posix()}/_Group_Asset_Manifest|Assets]]"
        member_badges = (
            ", ".join(
                f"[[{m[0].get('persona', m[1].name)}_Master_Profile_v3|{m[0].get('persona', m[1].name)}]] (#{m[2] + 1})"
                for m in members
            )
            if members
            else "*(None)*"
        )
        group_rows.append(
            f"| **`{g_name}`** | {tpl_link} | {ast_link} | **{len(members)}** | {member_badges} |"
        )

    roster_doc = dir_root / "01_Group_Index_and_Roster.md"
    roster_content = (
        "---\n"
        "title: \"Group Index and Soft-Linked Roster\"\n"
        "version: \"4.5.0\"\n"
        "tags:\n"
        "  - directory-hub\n"
        "  - soft-groups\n"
        "---\n\n"
        "# Group Index & Soft-Linked Roster (`v4.5.0`)\n\n"
        "> **Zero-Move Group Mobility:** Personas live in `05_Personality_Directory/Personas/`. Use `toon_tool.py assign-group <Persona> <GroupA>,<GroupB>` or `unassign-group <Persona> <Group>` to update soft links without moving folders.\n\n"
        "<!-- AUTO-SYNC:GROUP-ROSTER:START -->\n"
        + "\n".join(group_rows)
        + "\n<!-- AUTO-SYNC:GROUP-ROSTER:END -->\n"
    )
    assets_v4.write_text_in_place(roster_doc, roster_content)

    return len(persona_dirs), len(group_dirs)
