---
title: TOON v4.4 Validator, Component Assembler & Production Compiler
type: utility_script
version: "3.0.0"
toon_spec_version: "4.4.0"
status: active
target_folder: 01_TOON_Spec_&_Formatting
tags:
  - python
  - toon-v4
  - compiler
  - validator
---

# TOON v4.4 Validator, Component Assembler & Production Compiler
> **Vault Path:** `01_TOON_Spec_&_Formatting/TOON_Validator_and_Compiler_Utility.md`  
> **Purpose:** A self-contained, commented Python 3.11+ utility that (1) validates ````toon` code blocks inside Obsidian Markdown files against TOON v4.4 strict rules, (2) assembles modular `components/*.md` files and inherited `[[Guardrails]]` into a unified Master Profile, and (3) compiles a stripped, token-minimal Production file.

## 1. CLI Usage Instructions (via `uv`)

```bash
# 1. Validate all TOON blocks inside a Markdown file or entire directory
uv run toon_tool.py validate ./04_Personality_Examples/Aurora/Aurora_Master_Profile_v3.md

# 2. Assemble modular components + inherited guardrails into Master & Production files
uv run toon_tool.py compile ./04_Personality_Examples/Aurora --vault-root ./

# 3. Condense any Human-Readable Markdown/TOON file into pure Production TOON
uv run toon_tool.py condense ./04_Personality_Examples/Aurora/Aurora_Master_Profile_v3.md -o Aurora_prod.toon
```

---

## 2. Commented Python Implementation (`toon_tool.py`)

```python
#!/usr/bin/env python3
"""
TOON v4.4 Strict Validator, Modular Persona Assembler & Production Condenser.
Designed for the Obsidian Personality_Base v3.0 Vault Architecture.
"""

import argparse
import re
import sys
from pathlib import Path

SPEC_VERSION = "4.4.0"

# Regex matching fenced ```toon blocks inside Markdown files
TOON_FENCE_RE = re.compile(r"```toon\s*\n(.*?)\n```", re.DOTALL)

# Regex matching TOON v4.4 tabular and keyed-tabular array headers:
# Examples:
#   rules[4\t]{cat\trule\tcond}:
#   hexaco[6:\t]{score\tdim\teffect}:
#   tags[3]{a,b,c}:
TABULAR_HEADER_RE = re.compile(
    r"^([a-zA-Z0-9_-]+)\[(\d+)(:)?(\t|\|)?\]\{([^}]+)\}:\s*$"
)

# Regex matching inline primitive array headers: e.g., strengths[3]: a,b,c
INLINE_ARRAY_RE = re.compile(
    r"^([a-zA-Z0-9_-]+)\[(\d+)(\t|\|)?\]:\s*(.+)$"
)


def extract_toon_blocks(md_text: str) -> list[str]:
    """Extract all ```toon fenced code blocks from a Markdown document."""
    return TOON_FENCE_RE.findall(md_text)


def split_respecting_quotes(text: str, delim: str) -> list[str]:
    """Split a TOON row by active delimiter while ignoring delimiters inside double quotes."""
    parts: list[str] = []
    current: list[str] = []
    in_quotes = False
    escape = False

    for ch in text:
        if escape:
            current.append(ch)
            escape = False
        elif ch == "\\":
            current.append(ch)
            escape = True
        elif ch == '"':
            in_quotes = not in_quotes
            current.append(ch)
        elif ch == delim and not in_quotes:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)

    parts.append("".join(current))
    return parts


def validate_toon_strict(toon_text: str, source_name: str = "input") -> list[str]:
    """
    Validate a TOON v4.4 string in strict mode.
    Checks:
      1. 2-space indentation multiples (no tabs used for structural indentation).
      2. Exact [N] row counts for tabular and keyed-tabular headers.
      3. Delimiter consistency between header braces and row cells.
      4. Keyed-tabular 'key: cell1<delim>cell2' structure.
      5. Inline array [N] element count matching.
      6. Deprecated [0]: empty array syntax.
    """
    errors: list[str] = []
    lines = toon_text.splitlines()
    i = 0

    while i < len(lines):
        raw_line = lines[i]
        stripped = raw_line.strip()

        # Skip blank lines and full-line lexical comments (#)
        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        # Enforce spaces (never leading tabs) for structural indentation
        leading_ws = raw_line[: len(raw_line) - len(raw_line.lstrip())]
        if "\t" in leading_ws:
            errors.append(
                f"[{source_name}:{i+1}] Tab used for structural indentation; use 2 spaces."
            )

        indent = len(leading_ws)
        if indent % 2 != 0:
            errors.append(
                f"[{source_name}:{i+1}] Odd indentation ({indent} spaces); must be multiple of 2."
            )

        # Flag deprecated empty array syntax
        if re.match(r"^[a-zA-Z0-9_-]+\[0\]:\s*$", stripped):
            errors.append(
                f"[{source_name}:{i+1}] Deprecated '[0]:' empty array; use 'key: []' per TOON v4.4."
            )

        # Check Tabular or Keyed-Tabular Headers
        m_tab = TABULAR_HEADER_RE.match(stripped)
        if m_tab:
            key, count_str, is_keyed, delim_char, fields_str = m_tab.groups()
            expected_rows = int(count_str)
            delim = delim_char if delim_char else ","
            fields = fields_str.split(delim)
            expected_cols = len(fields)

            # Collect indented child rows belonging to this table
            rows: list[tuple[int, str]] = []
            j = i + 1
            while j < len(lines):
                r_line = lines[j]
                r_stripped = r_line.strip()
                if not r_stripped or r_stripped.startswith("#"):
                    j += 1
                    continue
                r_indent = len(r_line) - len(r_line.lstrip(" "))
                if r_indent <= indent:
                    break
                rows.append((j + 1, r_line.lstrip(" ")))
                j += 1

            # Verify row count matches [N]
            if len(rows) != expected_rows:
                errors.append(
                    f"[{source_name}:{i+1}] Table '{key}' declared [{expected_rows}] rows, found {len(rows)}."
                )

            # Verify column count and keyed prefix per row
            for r_num, r_content in rows:
                if is_keyed:
                    if ": " not in r_content:
                        errors.append(
                            f"[{source_name}:{r_num}] Keyed tabular row missing 'key: ': '{r_content}'"
                        )
                        continue
                    _, val_part = r_content.split(": ", 1)
                else:
                    val_part = r_content

                cols = split_respecting_quotes(val_part, delim)
                if len(cols) != expected_cols:
                    errors.append(
                        f"[{source_name}:{r_num}] Expected {expected_cols} columns {fields}, got {len(cols)} in '{r_content}'."
                    )

            i = j
            continue

        # Check Inline Primitive Arrays
        m_inline = INLINE_ARRAY_RE.match(stripped)
        if m_inline:
            key, count_str, delim_char, items_str = m_inline.groups()
            expected_len = int(count_str)
            delim = delim_char if delim_char else ","
            items = split_respecting_quotes(items_str, delim)
            if len(items) != expected_len:
                errors.append(
                    f"[{source_name}:{i+1}] Inline array '{key}' declared [{expected_len}], found {len(items)}."
                )

        i += 1

    return errors


def condense_toon(toon_text: str) -> str:
    """
    Strip all full-line # comments and redundant blank lines to produce
    token-minimal Production TOON v4.4 output.
    """
    condensed_lines = []
    for line in toon_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        condensed_lines.append(line.rstrip())
    return "\n".join(condensed_lines)


def resolve_guardrail_links(component_md: str, vault_root: Path) -> list[str]:
    """
    Scan 05_Inherited_Guardrails.md for Obsidian [[wikilinks]] pointing to
    03_Guardrails_&_Safety_Guidelines/*.md and extract their TOON guardrail rows.
    """
    links = re.findall(r"\[\[([^\]]+)\]\]", component_md)
    guardrail_dir = vault_root / "03_Guardrails_&_Safety_Guidelines"
    extracted_blocks: list[str] = []

    for link in links:
        target_name = link.split("|")[0].strip()
        candidate = guardrail_dir / f"{target_name}.md"
        if candidate.exists():
            blocks = extract_toon_blocks(candidate.read_text(encoding="utf-8"))
            for b in blocks:
                extracted_blocks.append(f"# INHERITED FROM: [[{target_name}]]\n{b}")
    return extracted_blocks


def compile_persona(persona_dir: Path, vault_root: Path) -> tuple[str, str]:
    """
    Assemble components/01..05 into:
      1. Human-Readable Master Markdown (with commented TOON v4.4)
      2. Condensed Production TOON (comments & prose stripped)
    """
    comp_dir = persona_dir / "components"
    persona_name = persona_dir.name
    assembled_toon_sections: list[str] = [
        f"# COMPILED MASTER PERSONA: {persona_name} (TOON v{SPEC_VERSION})"
    ]

    for comp_file in sorted(comp_dir.glob("*.md")):
        content = comp_file.read_text(encoding="utf-8")
        if comp_file.name.startswith("05_Inherited_Guardrails"):
            inherited = resolve_guardrail_links(content, vault_root)
            assembled_toon_sections.extend(inherited)
        blocks = extract_toon_blocks(content)
        for b in blocks:
            assembled_toon_sections.append(f"# SOURCE: components/{comp_file.name}\n{b}")

    full_toon = "\n\n".join(assembled_toon_sections)
    errors = validate_toon_strict(full_toon, source_name=f"{persona_name}_compiled")
    if errors:
        raise ValueError("Compilation aborted due to TOON v4.4 validation errors:\n" + "\n".join(errors))

    condensed = condense_toon(full_toon)
    master_md = (
        f"---\ntitle: {persona_name} Master Profile (Compiled v3.0)\n"
        f"type: compiled_persona\ntoon_spec_version: \"{SPEC_VERSION}\"\n---\n\n"
        f"# {persona_name} — Compiled Master Profile (v3.0)\n\n```toon\n{full_toon}\n```\n"
    )
    return master_md, condensed


def main() -> None:
    parser = argparse.ArgumentParser(description="TOON v4.4 Validator & Persona Compiler")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="Validate Markdown/TOON files")
    p_val.add_argument("target", type=Path, help="File or directory path")

    p_cond = sub.add_parser("condense", help="Strip prose and comments for production")
    p_cond.add_argument("input_file", type=Path)
    p_cond.add_argument("-o", "--output", type=Path, required=True)

    p_comp = sub.add_parser("compile", help="Compile modular persona components")
    p_comp.add_argument("persona_dir", type=Path)
    p_comp.add_argument("--vault-root", type=Path, default=Path("."))

    args = parser.parse_args()

    if args.cmd == "validate":
        files = [args.target] if args.target.is_file() else list(args.target.rglob("*.md"))
        all_errors = []
        for f in files:
            text = f.read_text(encoding="utf-8")
            blocks = extract_toon_blocks(text) if f.suffix == ".md" else [text]
            for idx, b in enumerate(blocks, 1):
                all_errors.extend(validate_toon_strict(b, f"{f.name}#block{idx}"))
        if all_errors:
            print("VALIDATION FAILED:")
            for err in all_errors:
                print(" -", err)
            sys.exit(1)
        print(f"SUCCESS: All TOON blocks passed strict v{SPEC_VERSION} validation.")

    elif args.cmd == "condense":
        text = args.input_file.read_text(encoding="utf-8")
        blocks = extract_toon_blocks(text) if args.input_file.suffix == ".md" else [text]
        out_text = "\n\n".join(condense_toon(b) for b in blocks)
        args.output.write_text(out_text, encoding="utf-8")
        print(f"Wrote condensed production TOON to {args.output}")

    elif args.cmd == "compile":
        master_md, condensed = compile_persona(args.persona_dir, args.vault_root)
        name = args.persona_dir.name
        (args.persona_dir / f"{name}_Master_Profile_v3.md").write_text(master_md, encoding="utf-8")
        (args.persona_dir / f"{name}_Production_Condensed_v3.md").write_text(
            f"```toon\n{condensed}\n```\n", encoding="utf-8"
        )
        print(f"Compiled Master and Condensed profiles for {name}.")


if __name__ == "__main__":
    main()
```

---

## Related Vault Documentation
* [[TOON_v4.4_Spec_Compliance_Guide]]
* [[Output_Modes_and_Token_Benchmarks]]
* [[00_Personality_Creation_Playbook_v3]]
