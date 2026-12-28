---
name: malodyv-skin-engineering
description: Create, modify, debug, review or explain MalodyV skins (皮肤), Composer info.asm, skin Lua callbacks, editor visual skins (.elua / 编辑器视觉皮肤), xLua, judgement, timing and native integration. Use for API documentation that needs MalodyV semantics. Skip unrelated Lua and mechanical text edits.
---

# MalodyV Skin Engineering

## Choose the scope

- Explanation and review are read-only. For an authorized fix, follow the affected path from metadata-selected entry through reachable Lua, callbacks, Composer nodes/settings, assets and native dependencies. For a new skin define that path. For documentation check only the relevant claims.
- Distinguish source, generated, backup, probe and live copies. Preserve unrelated edits and existing contracts. Back up unversioned or deployed files before overwriting, preserving paths and recording newly created files. Deploy only when requested.
- Resolve only facts that affect the result. If entry, API, version, units or index base is ambiguous, continue independent work and isolate the decision that needs evidence. Never infer an active copy from filenames.

## Find the contract

For Skin Lua implementation, start with [community Wiki v3](references/community-api-supplement.md), the maintainer-designated source-based baseline. Use its behavior when older official material disagrees. Follow contrary evidence from the exact target build and callback when available. Use official references for uncovered details, historical compatibility and questions about published contracts. Do not block implementation solely because a Wiki API is absent from the official tables.

Read the relevant section on demand. Use the [version ledger](references/version-ledger.md) for version-sensitive claims. Treat examples and historical observations as scoped to their recorded target. Load project conventions only when the task or inspected project identifies that project.

| Task | Reference and purpose |
|---|---|
| Editor visuals, OnEditorNote or OnEditorSeek | [Editor visuals](references/editor-visual-skin.md). Separate from Editor Lua plugins and gameplay. |
| Community implementation baseline, Composer labels, L1/L2 differences | [Wiki baseline](references/community-api-supplement.md) and [official cross-check](references/version-ledger.md#official-document-check) |
| xLua bindings, FindNoteByTimeV2, pooled objects or lane bases | [Runtime checks](references/xlua-runtime-contracts.md) |
| Basic callbacks or Module/Game API | [L1 defaults](references/community-api-supplement.md#l1-gameplay), [historical basic API](references/official-basic.md); [version ledger](references/version-ledger.md) for version-sensitive capabilities |
| Free Mode notes, custom judgement or callbacks | [L2 defaults](references/community-api-supplement.md#l2-free-mode), [Free runtime supplement](references/free-mode-runtime.md), then the needed table in [historical Free API](references/official-free-mode.md) |
| Composer layout, serialized fields, conditions, triggers | [Composer components](references/composer-components.md), [wire fields](references/composer-components.md#top-level-protobuf-fields), [Scenes](references/composer-components.md#applicability-conditions-scenes), [Triggers](references/composer-components.md#triggers-priority-and-unresolved-enums), [animation](references/composer-components.md#animationlua-ownership-and-retry); keep ordinary UI lookup, Note templates, Scenes and Triggers distinct |
| New skin or new Composer module conventions | [ASM creation](references/asm-creation.md); explicit user/project conventions override generator defaults |
| Legacy UIS/4.3.7 port | [Migration guide](references/legacy-uis-migration.md); linked BeatTube case is optional, target-specific evidence |
| Text, animation, locale, coordinates or UI data | [UI contracts](references/ui-data-animation.md); [Text API](references/textapi.md#observed-mapping), [unresolved text](references/textapi.md#lifecycle-handling) for placeholders |
| Score, accuracy, grade, Full Combo or long-note state | [Gameplay rules and event phases](references/player-gameplay-rules.md), [long notes](references/player-gameplay-rules.md#long-note-event-and-accuracy-rules) |
| Pause, rollback, offset shift or report interpretation | [Clock anomalies](references/gameplay-clock-anomalies.md#preferred-update-level-detection), [regression checks](references/validation.md#time-regression-checks) |
| Blank screen, loader, runtime files or deployment | Relevant sections of [runtime/deployment](references/runtime-deployment.md), [blank screen](references/runtime-deployment.md#blank-or-load-failure-diagnosis), [reports](references/runtime-deployment.md#file-output-and-json-reports) |
| Numerical/state/cache boundary | [Implementation safety](references/implementation-safety.md) |
| Dense-section or frame-cost work | [Performance](references/performance-engineering.md); measure before claiming improvement |
| Existing or justified new native boundary | [Native architecture](references/native-architecture.md) |
| Ambiguous chart lookup | [Chart identity](references/chart-identity.md), before changing difficulty math |
| Reusable implementation pattern | Selected module in [module catalog](references/reusable-modules.md); examples require target binding |
| Historical implementation provenance | [Provenance map](references/reference-module-provenance.md) or [Basic case](references/basic-mode-case-study.md), only when needed |
| Analyzer/MinaCalc project specifically | [Analyzer conventions](references/project-conventions.md); do not impose its filenames on other skins |

## Protect the affected behavior

- Bind callback signatures, receivers, units and index bases to evidence. A changelog name alone gives no signature. Fail clearly on missing requirements. Use a verified fallback only for optional features. Preserve unavailable data as such, never as a fabricated zero.
- Judgement/replay: define a per-event oracle before changing semantics. Include note identity and phase for holds. Keep raw events, order and duplicates.
- Timing: identify the clock and reset/rebase policy for derived state, including histories, cursors, smoothing, scales and geometry. A rollback within an attempt is distinct from Retry. Preserve the local peak across small reversals. Reproduce with non-zero state.
- Composer: give each continuously updated property one owner across ASM and Lua. Keep ordinary UI lookup, Note templates, Scenes and Triggers separate.
- Native: pure helpers can be tested offline. Prove load, ABI, scalar contracts and deterministic parity before gameplay activation. Measure performance on the same workload with unchanged gameplay/report semantics.

## Check and report

Select [checks by change](references/validation.md#scope-selection). Use [read-only tools](references/tools.md) when useful for Lua parsing, require tracing, ASM fields, ordered event comparison or deployment hashes. Treat evals/ as isolated test data, never as a skin template.

For consequential claims distinguish source (`official`, `community`, `source`, `editor`, `host`, `inferred`, `unknown`) from verification (`static`, `deterministic`, `simulated`, `host-verified`, `unverified`). Scope runtime evidence to version, platform, mode and callback. Keep community claims separate from official signatures. For material conflicts state which behavior you implemented and how to check it. A source-based guide remains `community` evidence until independently verified. Historical host observations do not verify a new target.

Report the result, changed files, actual checks and material gaps concisely. If host verification remains, give the fixture, action, expected visible result and logs on the intended target. Mock results cannot establish host FPS or acceptance. Include hashes and rollback scope for deployment.
