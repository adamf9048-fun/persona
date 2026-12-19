# persona
# Personality Base — TOON v4.4.0 Self-Healing Persona & Group Directory Vault (`v4.2.9`)

A modular, Obsidian-native persona engineering, psychometric calibration, and domain-adaptive stress-testing framework powered by **TOON v4.4.0** (Tab-Delimited Token-Oriented Object Notation).

## Key Capabilities (`v4.2.9`)
* **Centralized Configuration (`00_Vault_Control_Panel.md`):** Single source of truth for network endpoints (`default_base_url`), model defaults, psychometric invariants (`hexaco_H >= 0.88`, `hexaco_X >= 0.35`), and self-healing governance rules.
* **Multi-Directory & Group Inheritance (`05_Personality_Directory/`):** Phonebook-style A–Z roster (`00_Master_Persona_Directory.md`), multi-group assignment matrix (`01_Group_Index_and_Roster.md`), reusable group templates (`_Group_Template_and_Rules.md`), and context-scoped compilation (`compile <Name> --group <Group>`).
* **Asset & Sidecar Tracking (`asset_manifest.md`):** Automatic stem-based sidecar pairing (`.safetensors` + `.json`/`.png`, `.fbx`/`.glb` + `.mtl`, `.wav`, `.mp4`) with preserved human-editable `Notes` and group-level asset inheritance.
* **Dynamic Single-Persona Workbench (`03_Single_Persona_Workbench.md`):** Guided 6-stage lifecycle walkthrough with live persona focus, static group template mode, and blank starter mode.
* **Cross-Platform Background Watcher (`toon_tool.py watch --background`):** Detached file watcher for Windows, Linux, and macOS that auto-compiles profiles, syncs directory sheets, and refreshes Mermaid analytics on save.
* **Domain-Adaptive Drift & Sycophancy Stress Testing (`drift_probe_runner.py`):** 5-probe automated evaluation harness with deterministic pre-auditing and LLM scoring.

---

<!-- AUTO-SYNC:GIT-README:START -->
| Persona | Folder Location | Assigned Group(s) | Master Profile |
| :--- | :--- | :--- | :--- |
<!-- AUTO-SYNC:GIT-README:END -->

---

## Quickstart & CLI Reference (`uv run`)

All scripts use `uv` for zero-friction dependency isolation across **Windows, Linux, and macOS**. Run commands from the repository root (`Personality_Base/`):

```powershell
# 1. Compile all personas, sync directory rosters, scan assets/sidecars, and refresh Mermaid dashboards
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py batch-compile

# 2. Validate strict TOON v4.4.0 syntax and governance invariants across the entire vault
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py validate
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py check-governance

# 3. Load a single persona (with optional group context) into 03_Single_Persona_Workbench.md
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py workbench Bram --group Systems_and_Ops

# 4. Run domain-adaptive drift & sycophancy stress tests (uses 00_Vault_Control_Panel.md defaults)
uv run .\01_TOON_Spec_and_Formatting\drift_probe_runner.py batch-run --reset-cycles
```

---

## Background Auto-Compile Watcher (Cross-Platform)

Start the detached background watcher via Python (`uv run`) on **Windows, Linux, or macOS** without touching PowerShell execution policies or requiring digital signatures:

```powershell
# Start silently in the background (auto-compiles & syncs rosters on file save)
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py watch --background

# Check running status, PID, and log path
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py watch --status

# View recent background watcher logs (.toon_backups/toon_watch.log)
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py watch --logs

# Stop the background watcher cleanly
uv run .\01_TOON_Spec_and_Formatting\toon_tool.py watch --stop
```

---

## Windows PowerShell & Self-Signing Setup (Optional)

If you prefer using the native Windows Task Scheduler helper (`Manage_TOON_Watch.ps1`) or double-click launcher (`Launch_TOON_Watch.vbs`) under a strict `AllSigned` / `Restricted` PowerShell execution policy:

1. **Per-Invocation Bypass (Leaves System Policy Untouched):**
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\01_TOON_Spec_and_Formatting\Manage_TOON_Watch.ps1 -Action install-task
   ```
2. **Local Self-Signing for `AllSigned` Environments (One-Time Certificate + 3-Line Signer):**
   * *One-time certificate creation & user-store trust (no Admin rights required):*
     ```powershell
     $cert = New-SelfSignedCertificate -Subject "CN=LocalVaultCodeSign" -Type CodeSigningCert -CertStoreLocation Cert:\CurrentUser\My
     $store = New-Object System.Security.Cryptography.X509Certificates.X509Store("TrustedPublisher", "CurrentUser"); $store.Open("ReadWrite"); $store.Add($cert); $store.Close()
     $root = New-Object System.Security.Cryptography.X509Certificates.X509Store("Root", "CurrentUser"); $root.Open("ReadWrite"); $root.Add($cert); $root.Close()
     ```
   * *Unblock and sign all vault `.ps1` scripts whenever added or updated:*
     ```powershell
     $cert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert | Where-Object Subject -eq "CN=LocalVaultCodeSign" | Select-Object -First 1
     Get-ChildItem .\01_TOON_Spec_and_Formatting\*.ps1 | Unblock-File
     Get-ChildItem .\01_TOON_Spec_and_Formatting\*.ps1 | Set-AuthenticodeSignature -Certificate $cert
     ```

---

## Repository Layout

```text
Personality_Base/
├── 00_Vault_Home.md                      # Master navigation hub & auto-synced roster
├── 00_Vault_Control_Panel.md             # Centralized endpoints, model defaults & governance rules
├── 02_Persona_Analytics_Dashboard.md     # Native Mermaid HEXACO charts & rule-delta matrix
├── 03_Single_Persona_Workbench.md        # Guided 6-stage single-persona focus & template workbench
├── 04_Personality_Examples/              # 5 benchmark personas (Aurora, Kael, Lyra, Solis, Vesper)
├── 05_Personality_Directory/             # Scalable group directory, phonebook & asset manifests
│   ├── 00_Master_Persona_Directory.md
│   ├── 01_Group_Index_and_Roster.md
│   └── Groups/
│       ├── Creative_Studio/              # _Group_Template_and_Rules.md + Mira
│       ├── Systems_and_Ops/              # _Group_Template_and_Rules.md + Bram
│       └── Research_and_Analysis/        # _Group_Template_and_Rules.md + Talia
└── 01_TOON_Spec_and_Formatting/          # TOON v4.4.0 spec, modular CLI suite & diagnostics
```
