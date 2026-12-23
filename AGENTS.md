# agotrain contributor contract

## Purpose and ownership

- This repository owns AuraGo's synthetic tool-calling datasets, curated training
  contracts, validators, Python environments, and Needle3 research.
- Keep the `training/` layout so imports, dataset hashes, and experiment paths
  remain stable. `training/needle3/AGENTS.md` owns Needle3's additional contracts.
- AuraGo owns the runtime tool schemas, manuals, Go exporter, trace scrubber and
  importer. Do not copy its internal Go packages here. `aurago-revision` pins the
  exact source commit used by CI. `origin.json` records extraction provenance.

## Work guidance

- Store examples cover Node-RED selected inject triggers, OliveTin approved actions,
  Beszel reads, scoped FileBrowser reads, four Stirling PDF operations and two
  saved-project KiCad exports. Preserve paired DE/EN coverage and sparse arguments;
  never teach arbitrary shell commands, credentials, retries of uncertain actions,
  private signing keys or unsaved project exports.

- ECalc fixtures cover search/describe/calculate/open with valid calculator IDs and typed unit inputs in both corpus languages. Co-agent examples are session-scoped; stop requests are explicit. Preserve the complete existing Kaggle/FindIt/WhatsApp contracts during regeneration.
- ECalc also covers table, pinout, decode and encode. Storymaker covers six operations with synthetic projects. Allow silence on creation and export, local music IDs on creation, output options on render and the Video Studio offer on open. Never start a real job during validation.

- Preserve curated operation fixtures and tiers when schemas change. Update the
  source pin deliberately, regenerate with AuraGo, then validate both repositories.
- FindIt training fixtures are synthetic and read-only: cover `search`, `get`,
  `availability`, and `shortages` in both German and English, using example IDs
  and values rather than records from a user's physical inventory.
- The seven Kaggle tools require paired German/English operation coverage, SDK-valid structured arguments and no automatic retry of uncertain mutations. The 5,600-row pack retains the existing negative/discovery quotas and at least 500 connected multistep examples; language allocation stays 60% German and 40% English.
- `AURAGO_SOURCE` selects the AuraGo checkout for live catalog search; its default
  is the sibling `../AuraGo`. Pass `--source` and `--out` explicitly when exporting.
- Generated data are synthetic. Never commit user traces, credentials, environments,
  model weights, raw generations, cost ledgers, or reports. Trace staging requires
  explicit input and human review; the importer stays in AuraGo.
- Existing ignored experiments and spend ledgers were not migrated or reset. Find
  the existing private ledger before any paid continuation; a missing ledger is
  not authorization to start a new budget. No RunPod/GPU work is authorized by migration.
- Keep dependency vulnerabilities visible. Do not force incompatible Unsloth,
  Datasets or fsspec overrides. See `SECURITY.md`.
- Training CI checks out the exact reviewed PR head (push/dispatch: `github.sha`);
  `aurago-revision` separately pins the published canonical exporter candidate.
- Pin workflow actions to full commit SHAs, default to `contents: read`, and keep
  validation CPU-only. No credentials are needed for checkout or offline tests.
- Preserve unrelated work, stage explicit files, inspect the complete staged diff
  and scan for secrets before committing. Documentation and comments use English.
- For sub-agents use Luna at Extra High. Suggest a better solution when one exists.

- No automatic-retry (`tool_recovery`) example targets a mutation. The pinned
  exporter classifies fixtures with AuraGo's runtime action policy, retries only
  reads and rejects any conversation that repeats an identical mutating call.

- Native desktop examples cover all 25 `virtual_computer_ui` operations in German and English, bind an explicit workspace, and use fresh element/image references. Keep webpages on `virtual_browser`; uncertain native mutations must never receive automatic retry scenarios.

- Game Maker examples use a continuous file/build/preview/finish workflow. Frameworks and templates are optional; never teach mandatory design approval, gameplay validation, repair budgets or image quotas. Preview is server-bound to the active Studio job. Preserve paired DE/EN coverage for every current operation.
- Forma fixtures use synthetic model IDs, complete Forma-Pipe source and a pinned revision for changes and exports. Keep all seven operations covered in German and English, with mutations excluded from automatic retries.
- `network_radar` fixtures cover its six read-only operations in German and English with synthetic RFC1918 examples; Radar rejects documentation ranges. Leave `mode` out of the scan fixture: the rendered request never names it and quick is the default.

## Verification

- `.github/workflows/training.yml` is the canonical gate: pinned AuraGo exporter
  and importer tests, dataset and router regeneration checks, both uv lock checks,
  independent dataset/privacy validation, and offline Python tests.
- A clean AuraGo checkout must build and test without this repository. Its optional
  exporter integration tests require `AURAGO_TRAINING_DIR`; both CI workflows set it.
- Source revision, artifact hashes and held-out split identities must survive a
  refresh. Local CPU checks do not establish GPU or production training acceptance.

## Child DOX index

- `training/needle3/AGENTS.md` — category routing, manual selection, budgets,
  reproducibility, and separately authorized GPU lifecycle.
