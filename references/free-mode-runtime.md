# Free Mode Runtime Supplement

Read for Free Mode callback ownership and runtime differences. DOC is historical documentation; TARGET is source usage; LOG/PROBE is a scoped observation. Neither the case study nor a call seen in source proves availability on another host.

Start with [Wiki Free Mode defaults](community-api-supplement.md#l2-free-mode). Use the historical Free tables for gaps. Exact-target observations remain scoped to their build and callback.

Evidence tags: **DOC** bundled official documentation; **LOG** official changelog name only; **PROBE** Windows MalodyV `6.7.12` runtime observation; **TARGET** callable usage recovered from a working Free Mode script. Do not generalize **PROBE/TARGET** across versions, platforms, modes, or callbacks without retesting.

See the [pinned Free API](version-ledger.md#official-document-check) for finish/network signatures and [Wiki baseline](community-api-supplement.md#l2-free-mode) for the disputed Note origin and pooling behavior. [V2 traversal](xlua-runtime-contracts.md#pooled-note-search) uses bounded iteration and a nil sentinel.

## Runtime objects and callback scope

- **PROBE** `Chart`, `Note`, `Play`, and `Network` are userdata; `Play` identifies as a Free Mode judge controller. Global `Score` is `nil`; use documented `Play` setters for result state.
- **DOC** `CanPlay()` optionally filters charts; `OnProcessNote()` optionally preprocesses notes; `OnDrawNote(info)` and `OnNoteMove(info, mod, percent)` are required; `OnKey()` optionally handles raw keyboard input.
- **TARGET** A complete controller also uses `Init`, `Update`, inherited `OnInput`, and inherited `OnHit`. Obtain input/hit event objects inside their matching callbacks; do not cache them.
- Verify API presence in the callback that calls it. A method visible on an object during `OnProcessNote` may still be invalid there.

| Callback | Confirmed/recommended work |
|---|---|
| `CanPlay` | Read chart metadata; return support decision. |
| `Init` | Read Composer variables/files, clone normal modules, set miss window and static state. |
| `OnProcessNote` | Iterate chart/BPM data; call `Note:AddVirtual`. |
| `OnDrawNote(info)` | Select the current Note container and create its children. |
| `OnNoteMove(info, mod, percent)` | Update visible Note/container geometry each frame. |
| `Update` | Update ordinary UI and timeout/state cleanup. |
| `OnInput` / `OnKey` | Read `Game:InputEvent()` and implement raw-input judgment. |
| `OnHit` | Read `Game:HitEvent()` when consuming engine-produced judgments. |

## Chart and engine lists

- **DOC/PROBE** `Chart:ChartInfo(key)` returns a string. Numeric fields require `tonumber`; observed values include `key="4"`, `note="2659"`, and `bpm="170.00"`.
- **DOC/PROBE** `Chart:NoteCount()` and `Chart:BpmCount()` return numbers. `Chart:NoteAt(i)` and `Chart:BpmAt(i)` return userdata for valid indices.
- **DOC/PROBE** Chart collections are zero-based: iterate `for i = 0, count - 1`. Engine lists use `list.Length` and `list[0]`, not Lua `#list` or one-based iteration.
- **TARGET** BPM objects expose at least `time` and `bpm`; Note info commonly uses `nid`, `group`, `type`, `time`, `endtime`, `x`, `y`, `width`, `arrow`, `repeats`, and `segments` as documented.

## Virtual notes and drawing

- **DOC/TARGET** `AddVirtual` belongs to `Note`, not `Chart`, and is called only from `OnProcessNote`: `Note:AddVirtual(info)`.
- **PROBE** `Chart.AddVirtual` is `nil`; this does not indicate that virtual notes are unsupported.
- **TARGET** A virtual-note table with `type`, `time`, and `x` is accepted. One target also reads a custom field added to that table in later callbacks; treat arbitrary-field preservation as target-specific until probed.
- **DOC/TARGET** Call `Note:GetNoteModule(name[, group])` in `OnDrawNote`. The returned Note container is nonstandard and should not be assumed to support ordinary property animations.
- **TARGET** The returned container supports `root:AddSprite(name, file[, parent])` and `root:GetChild(name)`. A returned sprite supports `SetSlice(left, top, right, bottom)`.
- **PROBE** `Note.AddSprite`, `Note.AddGrid`, and `Note.GetChild` being `nil` during `OnProcessNote` is expected evidence of owner/callback scope, not evidence that container methods are absent.
- **DOC** `Note:GetGroup(name)` returns/creates a standard group container; `AddGrid` and grid `SetVertex` remain documented but were not exercised by this target.

## Movement and module properties

- **DOC/TARGET** `OnNoteMove(info, mod, percent)` runs every frame for visible Notes. `percent` is an engine list; `percent[0]` is the head progress where `0` means appearance and `1` means judgment time.
- **TARGET** Write `mod.X`, `mod.Y`, `mod.Scale`, and `mod.Alpha`; use `mod:GetChild(name)` for child-specific `Y`, `Height`, `Scale`, or `Alpha`. Created children also use `Order`.
- Preserve the target coordinate transform. Progress is not a screen coordinate and may exceed the nominal `0..1` interval before/after judgment.

## PlayMeta speed

- **TARGET** When supported by the host, `Game:PlayMeta("speed")` returns the effective play-speed multiplier for the current play session.
- Normalize with `tonumber` and treat positive values as multipliers; observed examples include `1.0`, `1.2`, `1.5`, and `0.8`, but the range is not universal.
- Use this value directly for speed-sensitive animation timing and hit-offset normalization. Do not combine it with `Game:PlayMeta("mod")` speed bits or a separate Composer Turbo correction.
- The exact callback/version contract remains target-specific; probe the call in the callback where it is consumed and use a neutral `1.0` fallback only for optional presentation with an accepted fallback policy; required judgement normalization must not silently assume no speed Mod.

## Play controller

The following are **DOC** and were visible in the **PROBE** unless noted:

| Call | Purpose / constraint |
|---|---|
| `Play:SetScore(int)` | Publish total score. |
| `Play:SetCombo(int)` | Publish current combo. |
| `Play:SetFullCombo(bool)` | Publish full-combo state. |
| `Play:SetAcc(float)` | Publish accuracy in `0..100`. |
| `Play:SetHP(float)` | Publish HP in `0..100`. |
| `Play:SetCountByType(judge, count)` | Publish counts for the four built-in result types. |
| `Play:SetFinish()` | End play and enter built-in results. |
| `Play:SetNoteFinish(nid)` | Mark a Note judged; prefer the documented `nid` argument. |
| `Play:FindNoteByTime(lower, upper)` | Return unfinished visible Notes around current time as a zero-based engine list. |
| `Play:SetMissTime(ms)` | Configure automatic miss delay. |

- **TARGET exception** One script passes full `info` to `SetNoteFinish`; this may be a permissive overload. Do not copy it unless the exact target is probed; use `info.nid` by default.
- **TARGET** Custom judgment code keeps its own score/combo/count state, then pushes it through the setters above. Do not expect a `Score` global.

## Input, hit, and general APIs

- **DOC/TARGET** `evt = Game:InputEvent()`; `evt:HitX()` returns mapped input X/lane (`-1` outside the hit area), and `evt:Type()` returns the input event enum. A target combines this with `Play:FindNoteByTime` for custom judgment.
- **DOC/TARGET** `hit = Game:HitEvent()`; `hit:JudgeResult()` returns the built-in result. Free Mode adds `hit:NoteInfoEx()` for full Note info.
- **DOC/TARGET** General calls used in Free Mode include `Game:Width()`, `Height()`, `Time()`, `AudioLength()`, and `ReadFile(name)`.
- **PROBE** `Game:Time()` returned a negative value during the pre-start countdown; do not clamp to zero unless the intended timeline explicitly requires it.
- **DOC/TARGET** `Module:Find`, `Clone`, `GetNumber`, and `GetBool` remain usable for ordinary UI/configuration. `Clone` is Init-only by documented contract.

## Post-6.2 observations

- **LOG/PROBE** `Game:PlayMeta` exists. On `6.7.12`, `PlayMeta("judge")` returned number `4`, `PlayMeta("mod")` returned number `0` with no Mod, and an unknown key also returned `0`; non-`nil` does not prove key validity.
- **TARGET** `PlayMeta("speed")` is used as a flow-speed input. That source-only observation did not establish type, units, or Mod values. The multiplier guidance above applies only when the consuming target has separately validated those properties; no universal guarantee follows.
- **LOG/PROBE** `Game:FileHash` is callable, but two unverified names returned `""`; that probe alone does not establish path scope or missing-file behavior. The later existing-file Basic/Key result is recorded in [chart identity](chart-identity.md); do not merge these different scopes.
- **LOG/PROBE** `Network:DoRequest` is a Free Mode function. `Network.OnResponse` is `nil`; the official global `OnResponse(tag, content)` signature is documented separately. This probe did not test delivery.

## Minimal original example

This example is illustrative, not a recovered target implementation; replace names/assets and probe the exact version.

```lua
local FX_TYPE = 101

function CanPlay()
    return tonumber(Chart:ChartInfo("key")) == 4
end

function OnProcessNote()
    Note:AddVirtual({ type = FX_TYPE, time = 1000, x = 1 })
end

function OnDrawNote(info)
    local root = Note:GetNoteModule(info.type == FX_TYPE and "effect" or "normal")
    root:AddSprite("body", info.type == FX_TYPE and "effect.png" or "note.png")
end

function OnNoteMove(info, mod, percent)
    local progress = percent[0]
    mod.Y = -540 + 1080 * progress
    if progress < 0 or progress > 1.1 then
        mod.Alpha = 0
    else
        mod.Alpha = 100
    end
end
```

## Supplied working reference case: semicircle custom judge

**TARGET (static source and ASM only):** A supplied working skin package contains `info.json`, `info.asm`, `test.lua`, 25 hit-light frames, Note/judgment images, and no additional Lua dependencies. Its metadata contains `mode=7` and `feature=10`; retain those numeric values as package observations, not recovered enum names. The `info.asm` parser finds 11 Composer modules, no applicability conditions, no triggers, and no duplicate IDs. The ordinary UI IDs used by Lua are `hitlight`, `best`, `cool`, `good`, and `miss`; do not reuse them as required IDs in another skin.

- `Init()` reads `Game:Width()`/`Height()`, resolves ordinary modules through `Module:Find`, configures `Play:SetMissTime`, and resets custom score/combo/judge counters through `DoRetry()`. This is a compact reference for separation of initialization and retry state, not proof that every callback runs in this order.
- `OnProcessNote()` inspects chart Notes and their zero-based `segments` engine list, then calls `Note:AddVirtual` for a visual effect. The script’s `for i = 1, count - 1` loop conflicts with the documented/probed zero-based Chart collection convention, so do **not** copy that outer-loop start: use `0 .. count - 1` unless the exact chart contract is independently established. Its source/virtual type numbers are rendering-algorithm choices, not global Note enums.
- `OnDrawNote(info)` selects a Note template and adds a sprite; `OnNoteMove(info, mod, p)` maps `p[0]` through a semicircle transform and hides locally marked Notes. The `0..255` X range, semicircle geometry, `info.extra`, and image filenames are case-specific. They demonstrate that a script can keep custom per-Note state and use progress as an interpolation input, not a screen coordinate.
- `OnInput()` gets `Game:InputEvent()`, checks only the Down event, maps screen hit coordinates to its own logical X range, then calls `Play:FindNoteByTime(-150, 150)` for custom timing judgment. `OnHit()` separately consumes the engine miss result through `Game:HitEvent()` and `NoteInfoEx()`. Treat custom input judgment and engine-result fallback as separate paths; probe their coexistence under Manual, AutoPlay, retry, and replay before changing either.
- Custom result state is published with `Play:SetScore`, `SetCombo`, `SetAcc`, `SetCountByType`, and `SetNoteFinish(info.nid)`. Visual effects use `Module:Shadow` on ordinary Composer modules plus `Play`/`DoAlpha`/`DoScaleX`/`DoScaleY` on the shadow. This confirms a useful presentation pattern, but shadow lifetimes, durations, and the score thresholds are target-specific.

Use this case to test a skill response: it should identify the callback scopes, retain the `0..count-1` list warning, separate general API evidence from the semicircle algorithm, and give a Manual/AutoPlay/Retry/Replay probe plan. It must not claim that `mode=7`, `feature=10`, Note types, judge result `4`, or the package's modules/assets are universal contracts.
