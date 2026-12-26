# Read-only checks

Run with Python 3.11+ from the skill directory, or resolve scripts relative to it and pass absolute project paths. Use only checks that address the task. No Lua is executed by these tools. Inspect JSON even on exit 0. Nonzero means review findings or a tool/input failure. If a dependency is absent use project equivalents or report the uncovered check.

| Command after `python -B` | Scope and limitations |
|---|---|
| `scripts/check_lua.py FILE [FILE ...]` | UTF-8/BOM, parser acceptance, repeated simple function declarations and top-level return presence. Requires Python luaparser (tested 4.0.1). Check the target dialect and return value manually. A callback entry often needs no return. |
| `scripts/inspect_skin.py ROOT ENTRY.lua` | Supply a metadata-confirmed relative entry. Same parser. Follow direct literal require candidates under ROOT via X.lua and X/init.lua. Empty or multiple candidates, shadowed require, aliases, conditional paths, custom loaders, dynamic names, assets and host availability require inspection. Never select a production copy by filename. |
| `scripts/inspect_asm.py INFO.ASM` | Raw protobuf only. Reports field/wire pairs, module types and duplicate Desc candidates by zero-based file order. See [wire map](composer-components.md#top-level-protobuf-fields). Desc as ID is family-specific. No enum, activation or precedence inference. Unknown payloads stay in the original. Never round-trip through this summary. |
| `scripts/compare_events.py EXPECTED.json ACTUAL.json` | Compare two ordered arrays of normalized objects exactly, including JSON numeric representation after Python decoding. Include attempt, note identity, phase, units and state where relevant. Preserve order, duplicates and raw inputs. First mismatch index is zero-based. Equal empty arrays prove no coverage. |
| `scripts/verify_deployment.py SOURCE DEST RELATIVE_FILE ...` | Compare SHA-256 for listed paths, including subdirectories. Missing on both sides fails. Compare backups to pre-change files separately. Neither matching files nor a successful launch identifies the active runtime entry. |
