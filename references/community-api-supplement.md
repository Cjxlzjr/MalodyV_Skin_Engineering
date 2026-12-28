# Community API supplement

Source: [Malody 玩家社区 Wiki, Skin Lua v3](https://malody.top/wiki?page=skin-lua-mav), displayed revision 2026-12-28 13:19. L1/L2/L3 are navigation labels used by the community. This is a gap analysis against [pinned official documents](version-ledger.md#official-document-check), not a new official API table. **All Wiki claims below are community / unverified on the target unless explicitly marked otherwise.** Verify receiver, callback and version before depending on them. See [editor visuals](editor-visual-skin.md) and [xLua](xlua-runtime-contracts.md).

## Composer names

Use these as search terms for the target Composer panel. Never translate list position into a protobuf enum, Lua ID or Text API placeholder. Verify each name with a one-variable export and the [wire map](composer-components.md#top-level-protobuf-fields).

- Back to front: `Background`, `PlayFieldBelow`, `PlayFieldAbove`, `Above`. Compare field tilt/scale with independent HUD anchors. Check portrait ratios, adjacent multitouch zones, Catch Hyperdash cues and mobile frame texture budgets. Lock scale only when required by the design.
- Default switches grouped by use: Pause, Watch, MPRank, ChartMeta, Cover, PlayField, TouchArea, Musicbar, Drum, Catcher, NoteLine, HitLight, PressLight, HP, Progress, Score, Combo, Acc, Judge, FastSlow.
- Scene selectors: Width, Height, Ratio, Platform, TrackAngle, TrackScale, RingDistance, PlayBy, Mod, Judge, NoteX, NoteY, NoteType, Arrow, BeatDenom, NoteWidth, NoteLen.
- Trigger labels: Press, Note, Chorus, Time, Progress, HP, Score, Combo, Acc, Judge, Fast, Slow, Best, Best20, Cool, Good, Miss. Additional live values: BPM, HP_Int, MaxCombo, TaikoHit, TaikoRemain, KPS, KPSMax, KPSTotal, NPS, NPSMax, NPSTotal.
- For text bindings check Score, Combo, MaxCombo, Acc, HP, HP_Int, Progress, AudioTime, TotalTime, Title, Artist, TitleOrg, ArtistOrg, Version, Creator, Mod, Mode, Judge, Best, Best20, Cool, Good, Miss, Player, Uid, KPSCurrent, KPSMax, KPSTotal, NPSCurrent, NPSMax, NPSTotal, TaikoHit, TaikoRemain, BPM. The Wiki heading says 35 but the visible list has 34 distinct names. Do not invent the extra one. Check [literal/unavailable handling](textapi.md#lifecycle-handling).
- Check image/fill, text/bitmap numbers, frame sequences, solids, sound, keyed video, touch areas, bar lines and typed variables in Composer. Their availability does not imply Lua constructors.

## L1 gameplay

- The Wiki describes a restricted environment without normal os/io, root-relative `require("foo")` and no parent traversal. Verify the active loader before splitting modules. Treat L1 `CanPlay()` as a proposed pre-load filter, `OnVarChange()` as a cue to refresh Module:GetBool/GetNumber/GetString and dependent layout, and `OnRetry()` as a possible replay-seek callback. Count actual calls on Retry, seek and resume separately.
- Official Basic documents `ReportCustomInfo()` returning a replay string and `Game:CustomInfo()` reading it. Test missing and older payloads. The Wiki also extends `OnKey()` to L1. Official Free documents it for L2. Avoid counting one physical key twice through OnInput and OnKey.
- For `Game:ChartInfo` the Wiki adds cid/sid, formatted BPM and imported osu keys hp/cs/ar/od/sm/tick. The official Free `Chart:ChartInfo` table lists the imported keys. Do not transfer them to Game without checking. Distinguish raw level/key/note counts from display formatting.
- `Game:FieldMeta` and `SetFieldMeta`: test Key scale 0.2–1.2, judge line and locked angle, Ring judge distance 0–10, Taiko scale 0.5–1.2, judge −400..200 and judgey −100..200. These are reported ranges, not universal clamp rules. The official Basic table marks TrackAngle and SceneScale with a 5.4.62 removal marker despite their appearance on the Wiki.
- Official `Game:PlayMeta` keys are speed, judge and mod. Treat judge 0..4 and an integer Mod mask as Wiki interpretations. Do not substitute the distinct `Play:GetJudge()` enum. Check effective speed once, including Turbo and slow play.
- The Wiki lists `Game:Log(str)` and describes `Game:SystemTime()` as elapsed milliseconds since skin load including pause. Verify log delivery, clock origin, and pause behavior against `Game:Time()` before interpreting deltas. Test the first and final note separately from media duration.
- File lookup hypothesis for ReadFile, ReadBytes and FileHash: skin, chart-prefixed, then original chart filename. A missing hash may be an empty string. `Game:WriteFile(file, str)` is described as skin-relative and `Game:WriteFileChart(file, str)` as chart-prefixed. Check [existing observations](runtime-deployment.md#file-output-and-json-reports). Test only on authorized disposable paths with distinct contents. No path traversal, no implicit writes. The Wiki places `ReadChartCustom(key)` on Chart for extra.custom, while the pinned Basic table places it on Game. Confirm receiver before use.
- The Wiki flags multiplayer restrictions from 6.4.22. Check current event rules separately. Do not promise eligibility or assume network access.

## L2 Free Mode

Start with [callback ownership](free-mode-runtime.md). For the official network and finish signatures see the [ledger](version-ledger.md#official-document-check). HTTP/2 and one automatic retry are Wiki claims. Avoid duplicate side effects and discard late responses from old attempts.

- Official Free places the Note root and group origins at screen center. The Wiki places the root at bottom left with children relative to parent center. Probe a small visible marker at (0,0) and at positive offsets, first ungrouped then grouped, with transforms neutral. Log screen size, anchor and callback. Do not globally translate coordinates based on either assumption.
- Wiki pooling model: allocate virtual notes in OnProcessNote, borrow a named pool root with optional group in OnDrawNote, recover children by name in OnNoteMove. Test fresh and reused images, sprite/grid parent offsets, vertex indices and order boundaries (reported approximately −32758..32762). Treat percent[0] as candidate head progress, then check segments through the tail.
- Try group child creation in Init and root child creation in OnDrawNote. Animate the group or child, not the Note root. Confirm multiplicative group alpha and rejection of group resize/width/height animations (reported −1).
- Treat `Play:IsLuck()`, `IsFlip()` and `IsInvert()` as candidates alongside documented IsAuto. Test SetMissTime with zero and a positive threshold. Reconcile engine Miss with manual completion by nid and phase. Publish score, combo, accuracy, HP, full combo and four judge counts through Play. Test finish separately.
- For `Play:FindNoteByTimeV2(lower, upper)` see [bounded traversal](xlua-runtime-contracts.md#pooled-note-search). Retain the documented original search until visibility, time bounds, order, completion and replay parity are established.
