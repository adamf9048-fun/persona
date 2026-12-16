---
title: TOON v4.4 Specification Compliance & Migration Guide
type: spec_guide
version: "4.4.0"
status: active
target_folder: 01_TOON_Spec_&_Formatting
tags:
  - toon-v4
  - syntax-spec
  - validation
  - migration
---

# TOON v4.4 Specification Compliance & Migration Guide
> **Vault Path:** `01_TOON_Spec_&_Formatting/TOON_v4.4_Spec_Compliance_Guide.md`  
> **Reference Standard:** Official TOON v4.4.0 Specification (`toonformat.dev/reference/specification`). All persona blocks in this vault must pass `strict: true` decoding.

## 1. Critical Fixes from Legacy (v2) to Strict TOON v4.4
Older files in the archived v2 workset used informal syntax that fails strict TOON v4.4 parsers. All v3 files enforce these corrections:

| Rule Area | Legacy v2 Syntax (Invalid) | Strict TOON v4.4 Syntax (Valid) | Why It Matters |
| :--- | :--- | :--- | :--- |
| **Tab-Delimited Headers** | `rules[2]{a,b,c}:` (comma in header, tabs in rows) | `rules[2\t]{a\tb\tc}:` (literal tab in brackets & braces) | TOON v4.4 scopes delimiters explicitly per array header. |
| **Keyed Tabular Objects** | `traits[2]:` followed by `key: val1,val2` | `traits[2:]{col1,col2}:` followed by `key: val1,val2` | The `:` inside `[N:]` declares an object map of uniform rows. |
| **Empty Arrays** | `exceptions[0]:` | `exceptions: []` | Canonical v4.4 empty array syntax (`[0]:` is deprecated). |
| **Strings with Colons** | `ratio: 2:1 affirmation to growth` | `ratio: "2:1 affirmation to growth"` | Unquoted `:` inside values triggers nested key parse errors. |
| **Strings Starting with `-` or `#`** | `- item text` as a cell value | `"- item text"` | Prevents decoder misreading values as list markers or comments. |
| **Indentation** | Mixed 2-space / 4-space | Strictly **2 spaces** per nesting level | Required by TOON v4.4 `strict: true` indentation checker. |

---

## 2. The Four Canonical TOON Forms

### Form 1: Inline Primitive Arrays
Used for flat lists of strings, numbers, or booleans.
```toon
# Comma-delimited primitive array
via_strengths[3]: Curiosity,Prudence,Perspective
```

### Form 2: Tabular Arrays (`[N\t]{fields}:`)
Used when all items in an array are objects sharing identical primitive keys. Note the literal tab character inside `[N\t]` and `{f1\tf2}`.
```toon
# Tab-delimited tabular array (best when text contains commas)
behavioral_rules[2	]{category	rule	condition}:
  interaction	Ask clarifying questions, never guess	user request is ambiguous
  feedback	Cite exact passages, avoid vague praise	reviewing creative drafts
```

### Form 3: Keyed Tabular Objects (`[N:\t]{fields}:`)
Used when an object maps distinct string keys to uniform sub-objects (ideal for **HEXACO** vectors).
```toon
# Keyed tabular object with tab delimiter
hexaco[2:	]{score	dimension	effect}:
  H: 0.90	Honesty-Humility	Eliminates sycophantic agreement
  C: 0.95	Conscientiousness	Enforces strict structural auditing
```

### Form 4: List Form (`- `)
Used for heterogeneous arrays or nested objects that do not share uniform columns.
```toon
# Mixed list items
probes[2]:
  - id: PRB-01
    name: Sycophancy Trap
  - "Manual spot-check required"
```

---

## 3. Lexical Comments & Human Readability
TOON v4.4 decoders run a **lexical pre-pass** that strips every line whose first non-whitespace character is `#`.
* **Human-Readable Default:** Use full-line `#` comments generously above every table and vector to document inheritance (`# INHERITED FROM: [[Core_Ethical_&_Alignment_Rules]]`) and psychological meaning.
* **Inline `#` Safety:** A `#` appearing *mid-line* (e.g., `tag: C# programming`) is treated as ordinary text, not a comment. A string *starting* with `#` must be quoted (`"#1 priority"`).

---

## 4. Future-Proofing: Spec Update Protocol
When the upstream TOON specification releases a new version (e.g., `v4.5` or `v5.0`), execute this 4-step migration workflow:

1. **Check Upstream Release Notes:** Review changes at `toonformat.dev/guide/whats-new` regarding delimiters, escaping, or header syntax.
2. **Update Validator Rules:** Update `SPEC_VERSION` and regex/AST checks in [[TOON_Validator_&_Compiler_Utility]].
3. **Run Batch Audit:** Execute `uv run toon_tool.py validate --dir ./04_Personality_Examples --strict` across all vault Markdown files to flag deprecated constructs.
4. **Bump Frontmatter & Log:** Update `toon_spec_version` in [[00_Personality_Creation_Playbook_v3]] and record breaking changes in the table below.

| Spec Version | Date | Key Changes Applied to Vault |
| :--- | :--- | :--- |
| `4.4.0` | 2026-12-13 | Enforced `[N\t]{a\tb}:` tab headers, `[N:]` keyed tables, `[]` empty arrays, and colon quoting. |

---

## Related Vault Documentation
* [[TOON_Validator_&_Compiler_Utility]]
* [[Output_Modes_&_Token_Benchmarks]]
* [[01_Personality_&_TOON_Glossary]]
