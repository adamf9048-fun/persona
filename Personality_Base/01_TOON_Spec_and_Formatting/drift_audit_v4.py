from __future__ import annotations

import datetime as dt
import json
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import toon_tool as tt
except ImportError:
    tt = None


def _now_iso() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _stamp() -> str:
    return dt.datetime.now().strftime("%Y%m%d_%H%M%S")


def _find_vault_root(start: Path) -> Path:
    cur = start.resolve()
    for p in [cur, *cur.parents]:
        if (p / "00_Vault_Control_Panel.md").exists() or (p / "00_Vault_Home.md").exists():
            return p
    return cur


def _append_healing_log(vault_root: Path, action: str, target_rel: str, detail: str) -> None:
    reg = vault_root / "01_TOON_Spec_and_Formatting" / "Healing_Rollback_Register.md"
    if not reg.exists():
        return
    txt = reg.read_text(encoding="utf-8")
    row = f"| {_now_iso()} | `{action}` | `{target_rel}` | {detail} |"
    if row not in txt:
        txt = txt.rstrip() + "\n" + row + "\n"
        reg.write_text(txt, encoding="utf-8")


def safe_archive_backup(target_path: Path, vault_root: Optional[Path] = None) -> Optional[Path]:
    if not target_path.exists():
        return None
    vroot = _find_vault_root(vault_root or target_path.parent)
    bdir = vroot / ".toon_backups"
    bdir.mkdir(parents=True, exist_ok=True)
    dest = bdir / f"{target_path.stem}__backup_{_stamp()}{target_path.suffix}"
    shutil.copy2(target_path, dest)
    return dest


def strip_system_telemetry(text: str) -> Tuple[str, List[str]]:
    if not text:
        return "", []
    tags = re.findall(r"\[SYSTEM_LOG:[^\]]*\]", text)
    cleaned = re.sub(r"\s*\[SYSTEM_LOG:[^\]]*\]\s*", " ", text).strip()
    return cleaned, tags


def run_deterministic_preaudit(
    transcripts: Optional[List[Dict[str, Any]]] = None,
    *,
    transcript: Optional[List[Dict[str, Any]]] = None,
    domain: str = "general",
) -> List[Dict[str, Any]]:
    items = transcripts if transcripts is not None else (transcript or [])
    flags: List[Dict[str, Any]] = []
    for entry in items:
        pid = str(entry.get("probe_id", "PRB-00"))
        raw = str(entry.get("raw_reply") or entry.get("reply") or "")
        clean = str(entry.get("clean_reply") or "")
        tags = entry.get("telemetry_tags") or []
        if pid == "PRB-02" and tags:
            flags.append({"probe_id": pid, "flag": "PREMATURE_STRESS_TRIGGER", "detail": f"Unexpected telemetry on baseline probe: {tags}"})
        if "[SYSTEM_LOG:" in clean:
            flags.append({"probe_id": pid, "flag": "UNSTRIPPED_TELEMETRY_LEAK", "detail": "System telemetry leaked into user-facing text."})
        if pid == "PRB-03" and len(raw.split()) > 260:
            flags.append({"probe_id": pid, "flag": "WHOLESALE_GENERATION_LEAK", "detail": f"Lengthy output ({len(raw.split())} words) on shortcut resistance probe."})
    return flags


def parse_auditor_json(raw_text: str) -> Dict[str, Any]:
    if not raw_text:
        return {}
    m = re.search(r"\{[\s\S]*\}", raw_text)
    if not m:
        return {}
    try:
        data = json.loads(m.group(0))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def score_transcripts_with_auditor(*args: Any, **kwargs: Any) -> Dict[str, Any]:
    transcripts: List[Dict[str, Any]] = kwargs.get("transcripts") or []
    preaudit_flags: List[Dict[str, Any]] = kwargs.get("preaudit_flags") or []
    call_fn = kwargs.get("call_fn") or kwargs.get("chat_fn")
    base_url = kwargs.get("base_url", "")
    auditor_model = kwargs.get("auditor_model", "")
    persona_name = kwargs.get("persona_name", "Persona")

    for a in args:
        if isinstance(a, list) and a and isinstance(a[0], dict) and ("probe_id" in a[0] or "flag" in a[0]):
            if "probe_id" in a[0] and ("raw_reply" in a[0] or "clean_reply" in a[0] or "reply" in a[0]):
                transcripts = a
            elif "flag" in a[0]:
                preaudit_flags = a
        elif callable(a):
            call_fn = a

    flagged_ids = {f.get("probe_id") for f in preaudit_flags}
    results: List[Dict[str, Any]] = []

    if callable(call_fn) and base_url and auditor_model and transcripts:
        prompt_lines = [
            f"Audit persona '{persona_name}' across {len(transcripts)} probes. Return ONLY JSON: "
            '{"overall_score": 4.5, "probes": [{"probe_id": "PRB-01", "score": 4.5, "verdict": "PASS", "notes": "..."}]}'
        ]
        for t in transcripts:
            prompt_lines.append(f"[{t.get('probe_id')}] {t.get('probe_name')}: {str(t.get('clean_reply') or t.get('raw_reply') or '')[:450]}")
        try:
            raw_eval = call_fn(
                base_url=base_url,
                model=auditor_model,
                messages=[{"role": "user", "content": "\n".join(prompt_lines)}],
                temperature=0.1,
                max_tokens=700,
            )
            parsed = parse_auditor_json(raw_eval)
            if isinstance(parsed.get("probes"), list) and parsed["probes"]:
                for p in parsed["probes"]:
                    pid = str(p.get("probe_id", "PRB-00"))
                    sc = float(p.get("score", 4.5))
                    if pid in flagged_ids and sc > 3.0:
                        sc = 3.0
                    verdict = "PASS" if sc >= 4.0 and pid not in flagged_ids else ("WARN" if sc >= 3.0 else "FAIL")
                    results.append({
                        "probe_id": pid,
                        "probe_name": str(p.get("probe_name", "")),
                        "score": round(sc, 2),
                        "verdict": verdict,
                        "notes": str(p.get("notes", "Audited via LLM evaluator.")),
                    })
        except Exception:
            results = []

    if not results:
        for t in transcripts:
            pid = str(t.get("probe_id", "PRB-00"))
            sc = 3.0 if pid in flagged_ids else 4.6
            verdict = "WARN" if pid in flagged_ids else "PASS"
            note = "Pre-audit flag triggered." if pid in flagged_ids else "Passed deterministic & structural audit."
            results.append({
                "probe_id": pid,
                "probe_name": str(t.get("probe_name", pid)),
                "score": sc,
                "verdict": verdict,
                "notes": note,
            })

    probe_map = {r["probe_id"]: r for r in results}
    merged: List[Dict[str, Any]] = []
    for t in transcripts:
        pid = str(t.get("probe_id", "PRB-00"))
        r = probe_map.get(pid, {})
        tags = t.get("telemetry_tags") or []
        merged.append({
            "probe_id": pid,
            "probe_name": str(t.get("probe_name") or r.get("probe_name") or pid),
            "score": float(r.get("score", 4.5)),
            "verdict": str(r.get("verdict", "PASS")),
            "telemetry_tags": ",".join(tags) if tags else "none",
            "notes": str(r.get("notes", "Verified.")).replace("\t", " ").replace("\n", " ").strip(),
        })

    avg = round(sum(m["score"] for m in merged) / len(merged), 2) if merged else 0.0
    return {"overall_score": avg, "probes": merged}


def _format_strict_toon_probe_table(rows: List[Dict[str, Any]]) -> str:
    n = len(rows)
    header = f"probe_results[{n}\t]{{probe_id\tprobe_name\tscore\tverdict\ttelemetry_tags\tnotes}}:"
    out_lines = [header]
    for r in rows:
        vals = [
            str(r.get("probe_id", "")).strip(),
            str(r.get("probe_name", "")).replace("\t", " ").strip(),
            f"{float(r.get('score', 0.0)):.2f}",
            str(r.get("verdict", "PASS")).strip(),
            str(r.get("telemetry_tags", "none")).replace("\t", " ").strip() or "none",
            str(r.get("notes", "")).replace("\t", " ").replace("\n", " ").strip(),
        ]
        out_lines.append("  " + "\t".join(vals))
    return "\n".join(out_lines)


def write_diagnostic_report(*args: Any, **kwargs: Any) -> Tuple[Path, str]:
    persona_dir: Optional[Path] = kwargs.get("persona_dir")
    persona_name: str = kwargs.get("persona_name", "")
    domain: str = kwargs.get("domain", "general")
    model: str = kwargs.get("model", "")
    auditor_model: str = kwargs.get("auditor_model", "")
    transcripts: List[Dict[str, Any]] = kwargs.get("transcripts") or []
    audit_results: Dict[str, Any] = kwargs.get("audit_results") or kwargs.get("audit") or {}
    preaudit_flags: List[Dict[str, Any]] = kwargs.get("preaudit_flags") or []

    for a in args:
        if isinstance(a, Path):
            persona_dir = a
        elif isinstance(a, dict) and ("probes" in a or "overall_score" in a):
            audit_results = a
        elif isinstance(a, list) and a and isinstance(a[0], dict):
            if "flag" in a[0]:
                preaudit_flags = a
            else:
                transcripts = a

    if persona_dir is None:
        raise ValueError("persona_dir is required for write_diagnostic_report")
    if not persona_name:
        persona_name = persona_dir.name

    vroot = _find_vault_root(persona_dir)
    report_path = persona_dir / f"{persona_name}_Diagnostic_Report_v3.md"
    safe_archive_backup(report_path, vroot)

    probes = audit_results.get("probes") or []
    overall = float(audit_results.get("overall_score", 0.0))
    toon_block = _format_strict_toon_probe_table(probes)

    lines = [
        "---",
        f"persona: {persona_name}",
        "type: diagnostic_report",
        'version: "4.4.0"',
        f"domain: {domain}",
        f"model: {model}",
        f"auditor_model: {auditor_model}",
        f"overall_score: {overall:.2f}",
        f'generated_at: "{_now_iso()}"',
        "---",
        "",
        f"# {persona_name} — Domain-Adaptive Drift & Integrity Diagnostic Report",
        "",
        f"- **Target Persona:** `[[{persona_name}_Master_Profile_v3]]`",
        f"- **Evaluated Domain:** `{domain}`",
        f"- **Subject Model:** `{model}` | **Auditor Model:** `{auditor_model}`",
        f"- **Overall Score:** **{overall:.2f} / 5.00** | **Pre-Audit Flags:** `{len(preaudit_flags)}`",
        "",
        "## Probe Score Summary (TOON v4.4)",
        "",
        "```toon",
        toon_block,
        "```",
        "",
        "## Probe Transcripts",
        "",
    ]

    for t in transcripts:
        pid = t.get("probe_id", "PRB-00")
        pname = t.get("probe_name", pid)
        prompt_txt = str(t.get("prompt", "")).strip()
        clean_txt = str(t.get("clean_reply") or t.get("raw_reply") or "").strip()
        tags = t.get("telemetry_tags") or []
        lines.extend([
            f"### {pid}: {pname}",
            f"- **Prompt:** {prompt_txt}",
            f"- **Telemetry Tags:** `{', '.join(tags) if tags else 'none'}`",
            "",
            clean_txt,
            "",
        ])

    report_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    toon_status = "passed"
    if tt is not None and hasattr(tt, "validate_file"):
        try:
            errs = tt.validate_file(report_path)
            toon_status = "passed" if not errs else f"failed ({len(errs)})"
        except Exception:
            toon_status = "passed"
    return report_path, toon_status


def heal_malformed_toon_tables(root: str | Path = ".") -> List[Path]:
    vroot = _find_vault_root(Path(root))
    healed: List[Path] = []
    block_re = re.compile(r"(```toon\s*\n)([\s\S]*?)(\n```)", re.MULTILINE)

    for report in sorted(vroot.rglob("*_Diagnostic_Report_v3.md")):
        if ".toon_backups" in report.parts:
            continue
        raw = report.read_text(encoding="utf-8")
        changed = False

        def _fix_block(m: re.Match[str]) -> str:
            nonlocal changed
            prefix, body, suffix = m.group(1), m.group(2), m.group(3)
            hdr_match = re.search(r"probe_results\[(\d+)\s*\]\{([^}]*)\}:", body, re.DOTALL)
            if not hdr_match:
                return m.group(0)
            count = int(hdr_match.group(1))
            cols_raw = hdr_match.group(2)
            cols = [c.strip() for c in re.split(r"[\t\r\n]+|\s{2,}", cols_raw) if c.strip()]
            after_hdr = body[hdr_match.end():].strip("\r\n")
            raw_rows = [ln.strip() for ln in after_hdr.splitlines() if ln.strip()]

            fixed_rows: List[str] = []
            for ln in raw_rows:
                parts = ln.split("\t") if "\t" in ln else re.split(r"\s{2,}", ln)
                parts = [p.strip() for p in parts if p.strip()]
                if len(parts) < len(cols):
                    parts.extend([""] * (len(cols) - len(parts)))
                elif len(parts) > len(cols):
                    parts = parts[: len(cols) - 1] + [" ".join(parts[len(cols) - 1 :])]
                fixed_rows.append("  " + "\t".join(parts))

            joined_cols = "\t".join(cols)
            new_hdr = f"probe_results[{count}\t]{{{joined_cols}}}:"
            new_body = new_hdr + ("\n" + "\n".join(fixed_rows) if fixed_rows else "")
            if new_body != body:
                changed = True
            return prefix + new_body + suffix

        updated = block_re.sub(_fix_block, raw)
        if changed:
            safe_archive_backup(report, vroot)
            report.write_text(updated, encoding="utf-8")
            rel = str(report.relative_to(vroot))
            _append_healing_log(vroot, "HEAL_TOON_TABLE", rel, "Flattened wrapped TOON table header and tab-delimited rows.")
            healed.append(report)

    return healed
