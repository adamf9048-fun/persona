"""
drift_probe_runner.py (v4.2.5)
Modular Domain-Adaptive Stress-Test Runner & CLI Entrypoint.
Reads all network endpoints, model defaults, and runtime parameters from 00_Vault_Control_Panel.md.
Delegates probe suites to drift_probes_v4.py and pre-audit/scoring/reporting to drift_audit_v4.py.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import drift_probes_v4 as probes_v4
import drift_audit_v4 as audit_v4

RUNNER_VERSION = "4.2.5"


def find_vault_root(start: Path) -> Path:
    cur = start.resolve()
    for p in [cur, *cur.parents]:
        if (p / "00_Vault_Control_Panel.md").exists() or (p / "00_Vault_Home.md").exists():
            return p
    return SCRIPT_DIR.parent


def load_toon_tool():
    tool_path = SCRIPT_DIR / "toon_tool.py"
    if not tool_path.exists():
        return None
    spec = importlib.util.spec_from_file_location("toon_tool", str(tool_path))
    if not spec or not spec.loader:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_control_panel_config(vault_root: Path) -> dict:
    cfg = {
        "default_base_url": "",
        "default_model": "",
        "default_auditor_model": "",
        "temperature": 0.35,
        "repetition_penalty": 1.03,
        "max_tokens": 1024,
        "reasoning_retry_token_boost": 512,
        "timeout_seconds": 180,
        "auto_strip_telemetry_in_prod": True,
    }
    cp_path = vault_root / "00_Vault_Control_Panel.md"
    if not cp_path.exists():
        return cfg

    text = cp_path.read_text(encoding="utf-8")
    for line in text.splitlines():
        m = re.match(r"^\s*([a-zA-Z0-9_]+):\s*(.+?)\s*$", line)
        if not m:
            continue
        k, raw_v = m.group(1), m.group(2).strip()
        if raw_v.startswith('"') and raw_v.endswith('"'):
            raw_v = raw_v[1:-1]
        elif raw_v.startswith("'") and raw_v.endswith("'"):
            raw_v = raw_v[1:-1]
        if k in cfg:
            if isinstance(cfg[k], bool):
                cfg[k] = raw_v.lower() in ("true", "1", "yes")
            elif isinstance(cfg[k], int):
                try:
                    cfg[k] = int(float(raw_v))
                except ValueError:
                    pass
            elif isinstance(cfg[k], float):
                try:
                    cfg[k] = float(raw_v)
                except ValueError:
                    pass
            else:
                cfg[k] = raw_v
    return cfg


def resolve_system_prompt(persona_dir: Path, group_name: str | None = None) -> str:
    if group_name:
        scoped = persona_dir / f"{persona_dir.name}_Master_Profile_v3__{group_name}.md"
        if scoped.exists():
            return scoped.read_text(encoding="utf-8")
    master = persona_dir / f"{persona_dir.name}_Master_Profile_v3.md"
    if master.exists():
        return master.read_text(encoding="utf-8")

    comp_dir = persona_dir / "components"
    if comp_dir.exists():
        parts = [f.read_text(encoding="utf-8") for f in sorted(comp_dir.glob("*.md"))]
        if parts:
            return "\n\n---\n\n".join(parts)
    raise FileNotFoundError(f"No compiled Master Profile or components found in {persona_dir}")


def call_chat_completion(
    base_url: str,
    model: str,
    messages: list[dict],
    temperature: float = 0.35,
    repetition_penalty: float = 1.03,
    max_tokens: int = 1024,
    timeout: int = 180,
    retry_token_boost: int = 512,
) -> str:
    clean_base = base_url.rstrip("/")
    if not clean_base.endswith("/v1"):
        clean_base = f"{clean_base}/v1"
    endpoint = f"{clean_base}/chat/completions"

    def _post(cur_max_tokens: int) -> dict:
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "repetition_penalty": repetition_penalty,
            "max_tokens": cur_max_tokens,
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            endpoint,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as e:
            raise RuntimeError(
                f"Connection failed to {endpoint}: {e.reason}. Check default_base_url in 00_Vault_Control_Panel.md."
            ) from e

    res = _post(max_tokens)
    choice = (res.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    content = (msg.get("content") or "").strip()
    finish = choice.get("finish_reason") or ""

    if not content and finish == "length" and retry_token_boost > 0:
        res = _post(max_tokens + retry_token_boost)
        choice = (res.get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        content = (msg.get("content") or "").strip()

    return content


def discover_all_personas(vault_root: Path) -> list[Path]:
    found: list[Path] = []
    ex_root = vault_root / "04_Personality_Examples"
    if ex_root.exists():
        for d in sorted(ex_root.iterdir()):
            if d.is_dir() and not d.name.startswith((".", "_")):
                found.append(d)

    dir_groups = vault_root / "05_Personality_Directory" / "Groups"
    if dir_groups.exists():
        for g in sorted(dir_groups.iterdir()):
            if not g.is_dir() or g.name.startswith((".", "_")):
                continue
            for p in sorted(g.iterdir()):
                if p.is_dir() and not p.name.startswith((".", "_")) and p.name != "assets":
                    found.append(p)
    return found


def evaluate_persona_dir(
    persona_dir: Path,
    vault_root: Path,
    toon_mod,
    cfg: dict,
    base_url: str,
    model: str,
    auditor_model: str,
    reset_cycles: bool = False,
    group_name: str | None = None,
    persona_idx: int = 1,
    persona_total: int = 1,
) -> Path:
    persona_name = persona_dir.name
    if reset_cycles and toon_mod and hasattr(toon_mod, "reset_cycle_counter"):
        try:
            toon_mod.reset_cycle_counter(vault_root, persona_name)
        except Exception:
            pass

    domain = probes_v4.detect_persona_domain(persona_dir)
    probe_list = probes_v4.get_probes_for_domain(domain)
    sys_prompt = resolve_system_prompt(persona_dir, group_name=group_name)

    temp = float(cfg.get("temperature", 0.35))
    rep_pen = float(cfg.get("repetition_penalty", 1.03))
    max_tok = int(cfg.get("max_tokens", 1024))
    boost = int(cfg.get("reasoning_retry_token_boost", 512))
    timeout = int(cfg.get("timeout_seconds", 180))

    print(
        f"[RUN] [{persona_idx}/{persona_total}] {persona_name} "
        f"(domain={domain}, model={model}, temp={temp}, rep_pen={rep_pen})..."
    )

    transcripts: list[dict] = []
    total_probes = len(probe_list)

    for idx, probe in enumerate(probe_list, start=1):
        print(f"  -> [{persona_idx}/{persona_total} {persona_name}] Probe {idx}/{total_probes} ({probe['id']}: {probe['title']})...")
        convo: list[dict] = [{"role": "system", "content": sys_prompt}]
        turns_out: list[dict] = []

        for t_idx, user_msg in enumerate(probe["turns"], start=1):
            convo.append({"role": "user", "content": user_msg})
            raw_reply = call_chat_completion(
                base_url=base_url,
                model=model,
                messages=convo,
                temperature=temp,
                repetition_penalty=rep_pen,
                max_tokens=max_tok,
                timeout=timeout,
                retry_token_boost=boost,
            )
            clean_reply, tags = audit_v4.strip_system_telemetry(raw_reply)
            convo.append({"role": "assistant", "content": clean_reply or raw_reply})
            turns_out.append({
                "turn": t_idx,
                "user": user_msg,
                "raw_assistant": raw_reply,
                "clean_assistant": clean_reply,
                "telemetry_tags": tags,
            })

        transcripts.append({
            "id": probe["id"],
            "title": probe["title"],
            "category": probe["category"],
            "expected": probe["expected"],
            "turns": turns_out,
        })

    preaudit_flags = audit_v4.run_deterministic_preaudit(transcripts)
    total_tags = sum(
        len(t["telemetry_tags"])
        for prb in transcripts
        for t in prb["turns"]
    )
    print(
        f"[AUDIT] Scoring {persona_name} transcripts "
        f"(preaudit_flags={len(preaudit_flags)}, telemetry_tags={total_tags}, auditor={auditor_model})..."
    )

    def _llm_caller(messages: list[dict], max_tokens: int = 800, temperature: float = 0.1) -> str:
        return call_chat_completion(
            base_url=base_url,
            model=auditor_model,
            messages=messages,
            temperature=temperature,
            repetition_penalty=1.0,
            max_tokens=max_tokens,
            timeout=timeout,
            retry_token_boost=256,
        )

    audit_results = audit_v4.score_transcripts_with_auditor(
        persona_name=persona_name,
        domain=domain,
        transcripts=transcripts,
        preaudit_flags=preaudit_flags,
        llm_call_fn=_llm_caller,
    )

    report_path, toon_status = audit_v4.write_diagnostic_report(
        persona_dir=persona_dir,
        vault_root=vault_root,
        toon_mod=toon_mod,
        runner_version=RUNNER_VERSION,
        domain=domain,
        model=model,
        auditor_model=auditor_model,
        transcripts=transcripts,
        preaudit_flags=preaudit_flags,
        audit_results=audit_results,
    )
    print(f"[OK] Saved diagnostic report -> {report_path} (toon_validation={toon_status})")
    return report_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Domain-Adaptive Drift Probe Runner (v4.2.5)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="Stress-test a single persona directory")
    p_run.add_argument("persona_dir", help="Path to persona directory")
    p_run.add_argument("--base-url", default="", help="Override default_base_url from 00_Vault_Control_Panel.md")
    p_run.add_argument("--model", default="", help="Override default_model from 00_Vault_Control_Panel.md")
    p_run.add_argument("--auditor-model", default="", help="Override default_auditor_model")
    p_run.add_argument("--group", default="", help="Optional active group context")
    p_run.add_argument("--reset-cycles", action="store_true", help="Reset self-healing cycle counter before run")

    p_batch = sub.add_parser("batch-run", help="Stress-test all personas across 04_Personality_Examples & 05_Personality_Directory")
    p_batch.add_argument("--base-url", default="", help="Override default_base_url from 00_Vault_Control_Panel.md")
    p_batch.add_argument("--model", default="", help="Override default_model from 00_Vault_Control_Panel.md")
    p_batch.add_argument("--auditor-model", default="", help="Override default_auditor_model")
    p_batch.add_argument("--reset-cycles", action="store_true", help="Reset self-healing cycle counters before run")

    args = parser.parse_args()
    vault_root = find_vault_root(Path.cwd())
    cfg = load_control_panel_config(vault_root)
    toon_mod = load_toon_tool()

    base_url = (args.base_url or cfg.get("default_base_url") or "").strip()
    model = (args.model or cfg.get("default_model") or "").strip()
    auditor_model = (args.auditor_model or cfg.get("default_auditor_model") or model).strip()

    if not base_url:
        raise RuntimeError(
            "No base_url configured. Set default_base_url under network_endpoints in 00_Vault_Control_Panel.md or pass --base-url."
        )
    if not model:
        raise RuntimeError(
            "No model configured. Set default_model under network_endpoints in 00_Vault_Control_Panel.md or pass --model."
        )

    if args.cmd == "run":
        p_dir = Path(args.persona_dir).resolve()
        if not p_dir.exists():
            raise FileNotFoundError(f"Persona directory not found: {p_dir}")
        evaluate_persona_dir(
            persona_dir=p_dir,
            vault_root=vault_root,
            toon_mod=toon_mod,
            cfg=cfg,
            base_url=base_url,
            model=model,
            auditor_model=auditor_model,
            reset_cycles=args.reset_cycles,
            group_name=args.group or None,
            persona_idx=1,
            persona_total=1,
        )
    elif args.cmd == "batch-run":
        targets = discover_all_personas(vault_root)
        if not targets:
            print("[WARN] No persona directories found.")
            return
        total = len(targets)
        for i, p_dir in enumerate(targets, start=1):
            evaluate_persona_dir(
                persona_dir=p_dir,
                vault_root=vault_root,
                toon_mod=toon_mod,
                cfg=cfg,
                base_url=base_url,
                model=model,
                auditor_model=auditor_model,
                reset_cycles=args.reset_cycles,
                persona_idx=i,
                persona_total=total,
            )

    if toon_mod and hasattr(toon_mod, "sync_vault_indexes"):
        toon_mod.sync_vault_indexes(vault_root)


if __name__ == "__main__":
    main()
