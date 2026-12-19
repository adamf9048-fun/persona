#!/usr/bin/env python3
"""
toon_git_v4.py (v4.5.1)
Automated Git file synchronization and pre-commit hook management for Personality_Base.
"""
from pathlib import Path
import re
import stat
from typing import Dict, List


GITIGNORE_CONTENT = """# Python & uv
__pycache__/
*.py[cod]
*$py.class
.venv/
venv/
.uv/

# Vault runtime backups & logs
.toon_backups/
*.tmp
*.bak

# Obsidian local workspace state (keep .obsidian/app.json, appearance.json, etc. tracked)
.obsidian/workspace.json
.obsidian/workspace-mobile.json
.obsidian/cache

# Large local binary weights & media (track lightweight asset_manifest.md instead)
*.safetensors
*.ckpt
*.pt
*.pth
*.bin
*.gguf
*.onnx
*.fbx
*.blend
*.mp4
*.mov
*.wav
*.flac
.DS_Store
Thumbs.db
"""

GITATTRIBUTES_CONTENT = """* text=auto eol=lf
*.md text eol=lf
*.py text eol=lf
*.base text eol=lf
*.ps1 text eol=crlf
*.vbs text eol=crlf
*.png binary
*.jpg binary
*.jpeg binary
*.webp binary
*.pdf binary
"""

PRE_COMMIT_HOOK = """#!/usr/bin/env sh
# Auto-installed by toon_tool.py install-git-hooks (v4.5.1)
set -e

if command -v uv >/dev/null 2>&1; then
    uv run ./01_TOON_Spec_and_Formatting/toon_tool.py validate
    uv run ./01_TOON_Spec_and_Formatting/toon_tool.py sync-indexes
else
    python3 ./01_TOON_Spec_and_Formatting/toon_tool.py validate
    python3 ./01_TOON_Spec_and_Formatting/toon_tool.py sync-indexes
fi

git add README.md 00_Vault_Home.md 05_Personality_Directory/00_Master_Persona_Directory.md 05_Personality_Directory/01_Group_Index_and_Roster.md 2>/dev/null || true
"""


def _write_in_place(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        existing = path.read_text(encoding="utf-8", errors="replace")
        if existing == content:
            return
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def _discover_personas_for_git(vault_root: Path) -> List[Dict[str, str]]:
    records: List[Dict[str, str]] = []
    seen = set()

    search_roots = [
        vault_root / "05_Personality_Directory" / "Personas",
        vault_root / "04_Personality_Examples",
    ]

    for root in search_roots:
        if not root.exists():
            continue
        for comp_dir in sorted(root.rglob("components")):
            if not comp_dir.is_dir():
                continue
            if any(part.startswith(".") for part in comp_dir.parts):
                continue
            p_dir = comp_dir.parent
            name = p_dir.name
            if name in seen:
                continue
            seen.add(name)

            id_file = comp_dir / "01_Identity_and_Embodiment.md"
            domain = "general"
            groups: List[str] = []
            if id_file.exists():
                txt = id_file.read_text(encoding="utf-8", errors="replace")
                m_dom = re.search(r"^domain:\s*[\"']?([^\s\"'#]+)[\"']?", txt, re.M)
                if m_dom:
                    domain = m_dom.group(1).strip()
                m_grp = re.search(r"^groups:\s*\[([^\]]*)\]", txt, re.M)
                if m_grp and m_grp.group(1).strip():
                    groups = [
                        g.strip().strip("'\"")
                        for g in m_grp.group(1).split(",")
                        if g.strip()
                    ]

            rel_path = p_dir.relative_to(vault_root).as_posix()
            records.append(
                {
                    "name": name,
                    "domain": domain,
                    "groups": ", ".join(groups) if groups else "—",
                    "path": f"`{rel_path}/`",
                }
            )

    records.sort(key=lambda r: r["name"].lower())
    return records


def sync_git_files(vault_root: Path) -> int:
    vault_root = Path(vault_root).resolve()
    personas = _discover_personas_for_git(vault_root)

    gitignore_path = vault_root / ".gitignore"
    if not gitignore_path.exists():
        _write_in_place(gitignore_path, GITIGNORE_CONTENT)

    gitattr_path = vault_root / ".gitattributes"
    if not gitattr_path.exists():
        _write_in_place(gitattr_path, GITATTRIBUTES_CONTENT)

    readme_path = vault_root / "README.md"
    if readme_path.exists():
        readme_text = readme_path.read_text(encoding="utf-8", errors="replace")
        start_tag = "<!-- AUTO-SYNC:GIT-README:START -->"
        end_tag = "<!-- AUTO-SYNC:GIT-README:END -->"
        if start_tag in readme_text and end_tag in readme_text:
            lines = [
                start_tag,
                f"Active Personas Tracked: **{len(personas)}** (`v4.5.1` Flat Registry + Soft-Group Architecture)",
                "",
                "| Persona | Domain | Soft Groups | Canonical Folder |",
                "| :--- | :--- | :--- | :--- |",
            ]
            if personas:
                for p in personas:
                    lines.append(
                        f"| **{p['name']}** | `{p['domain']}` | {p['groups']} | {p['path']} |"
                    )
            else:
                lines.append("| — | — | — | — |")
            lines.append(end_tag)

            pattern = re.compile(
                re.escape(start_tag) + r".*?" + re.escape(end_tag),
                re.DOTALL,
            )
            new_readme = pattern.sub("\n".join(lines), readme_text)
            _write_in_place(readme_path, new_readme)

    print(f"[SYNC] Updated GIT-README roster in README.md ({len(personas)} personas)")
    return len(personas)


def install_git_hooks(vault_root: Path) -> None:
    vault_root = Path(vault_root).resolve()
    _write_in_place(vault_root / ".gitignore", GITIGNORE_CONTENT)
    _write_in_place(vault_root / ".gitattributes", GITATTRIBUTES_CONTENT)
    sync_git_files(vault_root)

    git_dir = vault_root / ".git"
    if git_dir.exists() and git_dir.is_dir():
        hooks_dir = git_dir / "hooks"
        hooks_dir.mkdir(parents=True, exist_ok=True)
        hook_file = hooks_dir / "pre-commit"
        _write_in_place(hook_file, PRE_COMMIT_HOOK)
        try:
            mode = hook_file.stat().st_mode
            hook_file.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        except OSError:
            pass
        print(f"[OK] Installed pre-commit hook -> {hook_file}")
    else:
        print("[WARN] .git directory not found; wrote .gitignore, .gitattributes, and synced README.md.")
