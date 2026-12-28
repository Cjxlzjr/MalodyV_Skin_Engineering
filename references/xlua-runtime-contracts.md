# xLua runtime checks

[Community Wiki v3, sections II–V](https://malody.top/wiki?page=skin-lua-mav), 2026-12-28. **Implementation baseline · community** unless attributed to the [official snapshot](version-ledger.md#official-document-check). Preserve target-specific bindings where already established.

## Values and callbacks

- Call bound methods with `:` and access fields with `.`. Keep booleans distinct from numbers (especially SetFullCombo). Test integer Alpha 0..100 including fractional input, RGB 0..255 and filled Value 0..100. Check reported 1080 logical height, aspect-dependent width and positive clockwise degrees with a visible asymmetric marker.
- Separate Lua tables from host collections. Official Free shows zero-based list indexing and Length. Test `percent`, `segments` and search results independently. The Wiki gives `bytes.Count` for ReadBytes versus `array.Length` for fixed arrays. Do not assume # or ipairs works on host objects.
- Read hit/input objects only during the matching callback. Copy scalar facts before another event. On a known first/last-lane chord compare note.x, hit and input HitX and HitY. Default to zero-based note.x and one-based mapped HitX. Convert once at the lane comparison boundary. For 4K check 0 → 1 and 3 → 4. Official Free describes note.x starting at 1. Avoid double conversion on already normalized data. Collection index and lane number are independent. Official Basic allows input X = −1 outside the field. The Wiki reports raw OnKey coordinates 0, Source as key code, versus keyboard lane −1 or touch finger ID. Verify Down/Move/Up and raw key identity separately.
- Official Basic uses positive early and negative late offset. Test the tail separately with tail judgement enabled. Record JudgeResult, Time, NoteTime, NoteWidth, NoteType, NoteInfo (arrow, Taiko hit/remain) and Free NoteInfoEx when available. The Wiki adds hit/input Time() in ms and zero as None for input type and arrow. Confirm availability before using these as timestamps or defaults. Keep extra judgement types separate from the four summary counts. Compare [historical enums](official-basic.md) against actual events.
- Measure Update cadence with game and system clocks. The Wiki describes up to 1000 Hz or every second frame depending on device. Use clock interpolation and [rollback handling](gameplay-clock-anomalies.md) instead of frame increments. Test uncaught Init failures only in an isolated copy. Missing callbacks can indicate script deactivation.

## Pooled note search

The pinned Free table documents `Play:FindNoteByTime(lower, upper)` for visible unfinished notes. The Wiki describes V2 as an optional relative-time search with reusable storage. Verify negative/positive bounds, inclusivity, visibility, no-match nil, and whether capacity exceeds valid count. Do not retain results, yield or issue a nested search while consuming them.

```lua
local function visitMatches(notes, visit)
    if notes == nil then return end
    for i = 0, notes.Length - 1 do
        local note = notes[i]
        if note == nil then break end
        visit(note.nid, note.time, note.x)
    end
end
```

Use this traversal for the Wiki V2 shape. Gate V2 on availability when supporting multiple builds. The upper bound protects full buffers. The nil check protects short results with stale entries after the sentinel. Compare nil, zero length, full, short-after-full, chords and completed notes against an ordered oracle. A failed or unavailable search must not silently become an empty hit window.

## UI and audio

- Missing Module:Find may return an inert object outside debugging. Verify a visible property on the correct active Desc. Official Basic limits Clone to Init. Runtime nil, pooled Shadow reuse and inverse-speed lifetime scaling during slow play are Wiki claims. Set position, color, alpha and all changed properties on every borrow.
- Use module Do* methods and the returned animation ID with CancelAnimate. Test single-axis and paired move, scale and resize. The Wiki says the second axis inherits timing, ease and repeat fields. Check start/finish, from/to, delay, repeats (0 = one play), repeatType (0/1/2), ease (0/1/2/100) and custom p1..p4. Avoid reserved end/repeat. Verify unknown table fields do not silently default in animation and AddVirtual inputs.
- Check Init animation replay, runtime pool clearing on Retry and overlap cancellation independently. Keep one owner per property even if an engine cancels prior animations. Compare fixed-time samples before and after seek.
- Wiki audio candidates: Audio:Load handles may begin at 0 with −1 for failure, Play volume 0..100, Stop by handle, silence during replay reconstruction. Verify a known asset and missing asset independently.
