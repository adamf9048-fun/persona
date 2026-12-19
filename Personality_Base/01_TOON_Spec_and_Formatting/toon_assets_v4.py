"""
toon_assets_v4.py (v4.3.6)
Self-healing asset & sidecar tracker for personas and groups.
Supports automatic stem-based sidecar pairing, preserved user Notes, and group asset inheritance.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".svg"}
LORA_EXTS = {".safetensors", ".ckpt", ".pt", ".bin", ".gguf"}
MESH_EXTS = {".obj", ".fbx", ".glb", ".gltf", ".blend", ".stl", ".usd", ".usda", ".usdc"}
AUDIO_EXTS = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac"}
VIDEO_EXTS = {".mp4", ".webm", ".mov", ".mkv", ".avi"}
SIDECAR_EXTS = {".json", ".yaml", ".yml", ".info", ".mtl", ".txt", ".srt", ".vtt", ".xml"}
IGNORED_SYSTEM_FILES = {"asset_manifest.md", "_group_asset_manifest.md", "_group_template_and_rules.md", ".gitkeep", ".ds_store", "thumbs.db"}


def write_text_in_place(path: Path | str, content: str) -> bool:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    normalized = content.replace("\r\n", "\n")
    if p.exists():
        existing = p.read_text(encoding="utf-8").replace("\r\n", "\n")
        if existing == normalized:
            return False
    p.write_text(normalized, encoding="utf-8", newline="\n")
    return True


def _classify_ext(ext: str) -> str:
    e = ext.lower()
    if e in IMAGE_EXTS:
        return "Image"
    if e in LORA_EXTS:
        return "LoRA / Model"
    if e in MESH_EXTS:
        return "3D Mesh"
    if e in AUDIO_EXTS:
        return "Voice / Audio"
    if e in VIDEO_EXTS:
        return "Video"
    return "Other"


def _human_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    if size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


def _parse_existing_notes(manifest_path: Path) -> Dict[str, str]:
    notes_map: Dict[str, str] = {}
    if not manifest_path.exists():
        return notes_map
    text = manifest_path.read_text(encoding="utf-8")
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|") or s.startswith("| ---") or "Primary File" in s or "Asset File" in s:
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) >= 5:
            file_cell = re.sub(r"[`\[\]]", "", cells[0]).split("|")[0].strip()
            note_cell = cells[-1].strip()
            if file_cell and note_cell and note_cell != "-":
                notes_map[file_cell] = note_cell
    return notes_map


def _collect_asset_files(base_dir: Path | str) -> List[Tuple[str, Path]]:
    bdir = Path(base_dir)
    if not bdir.exists():
        return []
    found: List[Tuple[str, Path]] = []
    # Scan root of persona/group (excluding .md files and system folders)
    for item in sorted(bdir.iterdir(), key=lambda x: x.name.lower()):
        if item.is_file():
            low = item.name.lower()
            if low in IGNORED_SYSTEM_FILES or low.endswith(".md"):
                continue
            found.append((item.name, item))
    # Scan assets/ subfolder recursively
    assets_sub = bdir / "assets"
    if assets_sub.exists() and assets_sub.is_dir():
        for item in sorted(assets_sub.rglob("*"), key=lambda x: str(x).lower()):
            if item.is_file():
                low = item.name.lower()
                if low in IGNORED_SYSTEM_FILES:
                    continue
                rel = item.relative_to(bdir).as_posix()
                found.append((rel, item))
    return found


def _pair_primary_and_sidecars(files: List[Tuple[str, Path]]) -> List[dict]:
    by_stem: Dict[str, List[Tuple[str, Path]]] = {}
    for rel, path in files:
        # Handle double extensions like model.civitai.info -> stem "model"
        stem = path.name.split(".")[0].lower()
        by_stem.setdefault(stem, []).append((rel, path))

    entries: List[dict] = []
    for stem, group in sorted(by_stem.items(), key=lambda kv: kv[0]):
        primaries = [g for g in group if g[1].suffix.lower() not in SIDECAR_EXTS]
        sidecars = [g for g in group if g[1].suffix.lower() in SIDECAR_EXTS]
        if not primaries:
            # Promote first file to primary if only sidecar-type files share this stem
            primaries = [sidecars[0]]
            sidecars = sidecars[1:]
        for idx, (rel, path) in enumerate(primaries):
            attached = [s[0] for s in sidecars] if idx == 0 else []
            entries.append(
                {
                    "rel": rel,
                    "path": path,
                    "stem": stem,
                    "category": _classify_ext(path.suffix),
                    "size": _human_size(path.stat().st_size),
                    "sidecars": attached,
                }
            )
    return entries


def _resolve_group_dirs(target_dir: Path, inherited_group_dirs: Optional[List[Path | str]]) -> List[Path]:
    if not inherited_group_dirs:
        return []
    # Locate vault root by walking up to 05_Personality_Directory or 04_Personality_Examples
    vault_root = target_dir.parent
    for parent in target_dir.parents:
        if (parent / "05_Personality_Directory").exists() or (parent / "00_Vault_Home.md").exists():
            vault_root = parent
            break
    resolved: List[Path] = []
    for g in inherited_group_dirs:
        if isinstance(g, Path):
            if g.exists():
                resolved.append(g)
            else:
                cand = vault_root / "05_Personality_Directory" / "Groups" / g.name
                if cand.exists():
                    resolved.append(cand)
        elif isinstance(g, str):
            p = Path(g)
            if p.exists() and p.is_dir():
                resolved.append(p)
            else:
                cand = vault_root / "05_Personality_Directory" / "Groups" / g.strip()
                if cand.exists():
                    resolved.append(cand)
    return resolved


def sync_asset_manifest(
    target_dir: Path | str,
    is_group: bool = False,
    inherited_group_dirs: Optional[List[Path | str]] = None,
) -> Path:
    tdir = Path(target_dir)
    assets_dir = tdir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    manifest_name = "_Group_Asset_Manifest.md" if is_group else "asset_manifest.md"
    manifest_path = tdir / manifest_name

    existing_notes = _parse_existing_notes(manifest_path)
    local_files = _collect_asset_files(tdir)
    entries = _pair_primary_and_sidecars(local_files)
    local_stems = {e["stem"] for e in entries}

    lines = [
        "---",
        f"owner: {tdir.name}",
        f"scope: {'group' if is_group else 'persona'}",
        "toon_version: 4.4.0",
        "---",
        "",
        f"# {'Group' if is_group else 'Persona'} Asset & Sidecar Manifest — {tdir.name}",
        "",
        "> [!tip] Stem-Based Sidecar Pairing & Preserved Notes",
        "> Drop images, LoRAs (`.safetensors`), 3D meshes (`.glb`/`.fbx`), voices (`.wav`/`.mp3`), or videos into `assets/`. Files sharing a filename stem (e.g. `avatar.safetensors` + `avatar.json` + `avatar.png`) are paired automatically, and your **Notes** column is preserved across re-scans.",
        "",
        "## 1. Local Assets & Paired Sidecars",
        "",
        "| Primary File | Category | Size | Paired Sidecars | Notes |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]

    if not entries:
        lines.append("| *(No local assets in `assets/` yet)* | - | - | - | Drop files into `assets/` and run `scan-assets` |")
    else:
        for e in entries:
            sc_str = ", ".join(f"`{s}`" for s in e["sidecars"]) if e["sidecars"] else "-"
            note = existing_notes.get(e["rel"], "-")
            lines.append(f"| `{e['rel']}` | {e['category']} | {e['size']} | {sc_str} | {note} |")

    resolved_groups = _resolve_group_dirs(tdir, inherited_group_dirs)
    if not is_group:
        lines.extend(
            [
                "",
                "## 2. Inherited Group Assets (Context-Activated)",
                "",
                "| Group | Primary File | Category | Size | Paired Sidecars | Override Status |",
                "| :--- | :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        inherited_rows: List[str] = []
        for g_dir in resolved_groups:
            g_files = _collect_asset_files(g_dir)
            g_entries = _pair_primary_and_sidecars(g_files)
            for ge in g_entries:
                sc_str = ", ".join(f"`{s}`" for s in ge["sidecars"]) if ge["sidecars"] else "-"
                status = "Overridden by Local Asset" if ge["stem"] in local_stems else "Active in Group Context"
                inherited_rows.append(
                    f"| [[{g_dir.name}/_Group_Template_and_Rules\|{g_dir.name}]] | `{ge['rel']}` | {ge['category']} | {ge['size']} | {sc_str} | {status} |"
                )
        if not inherited_rows:
            lines.append("| *(No inherited group assets active)* | - | - | - | - | - |")
        else:
            lines.extend(inherited_rows)

    lines.append("")
    write_text_in_place(manifest_path, "\n".join(lines))
    return manifest_path


def sync_persona_asset_manifest(
    persona_dir: Path | str,
    groups: Optional[List[Path | str]] = None,
) -> Path:
    return sync_asset_manifest(
        target_dir=Path(persona_dir),
        is_group=False,
        inherited_group_dirs=groups,
    )


def sync_group_asset_manifest(group_dir: Path | str) -> Path:
    return sync_asset_manifest(
        target_dir=Path(group_dir),
        is_group=True,
        inherited_group_dirs=None,
    )
