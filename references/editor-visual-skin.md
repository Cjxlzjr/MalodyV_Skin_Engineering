# Editor visual skins (.elua)

**Default implementation guide · community**: [Wiki v3, section IV](https://malody.top/wiki?page=skin-lua-mav), 2026-12-28. The [pinned official skin pages](version-ledger.md#official-document-check) do not document this interface. Use these defaults for editor visuals and check the target with the acceptance steps below. Keep visual overrides separate from gameplay scripts and chart-editing plugins.

## Entry and isolation

- Confirm the editor skin entry in the target. The Wiki describes `editor/main.elua`, possible legacy root Lua, an independent environment and a separate require cache. For `require("util")` check `editor/util.elua` first. Avoid slash, backslash, colon and parent traversal in names. Test isolation with distinct constants in like-named gameplay and editor modules.
- Default globals: Game, Module, Chart, Audio. Do not rely on Play, Note, Network or plugin Editor commands. The Wiki reports that Game:WriteFile, Game:WriteFileChart and Game:SetFieldMeta do nothing and file reads/hash lookup stay inside the skin. Keep the visual script read-only regardless of host enforcement.
- Check Init, Update, OnRetry and OnVarChange independently. The reported `OnEditorSeek(time)` runs on scroll/jump with Update as fallback if absent. Verify time units, both directions and the absent-callback path. Rebase derived visual state without modifying chart notes.

## Per-note overrides

The Wiki limits `OnEditorNote(note, visual)` to visible notes. Read fields immediately and reapply a complete style on re-entry. Never mutate note data or keep the visual handle across callbacks. Default methods: `visual:SetSprite(part, file)` relative to the editor image directory and `visual:SetColor(part, r, g, b)` with RGB 0..255. Check main, head, body, tail, node, arrow and background individually.

Example for a **confirmed Key** fixture with numeric times and beatDenom. Palette choices are local to the example.

```lua
function OnEditorNote(note, visual)
    local accent = note.beatDenom == 4
    local r, g, b = accent and 255 or 150, 180, 230
    if note.endtime and note.endtime > note.time then
        visual:SetColor("head", r, g, b)
        visual:SetColor("body", r, g, b)
        visual:SetColor("tail", r, g, b)
    else
        visual:SetColor("main", r, g, b)
    end
end
```

Candidate style selectors by family: key.note/hold, pad.note/hold, catch.note/rain, ring.note/hold, slide.note/wipe/segment, live.note, cube.note and taiko.don/ka/roll/balloon (expand each suffix with the family, e.g. `key.hold`). Check `.selected` and part variants. Field targets: field.judge, field.column, field.column.limit, field.beat and field.divide.

## Acceptance

Compare a tap, hold, unknown denominator and selected note before/after scrolling out and back. Expect the chosen palette on the intended parts only, correct reset on reuse and unchanged chart contents. Record build, platform, mode, entry, callbacks, note identity and visible output. The Wiki reports callback exceptions can disable scripting while static animation continues. Diagnose with a minimal isolated copy and host logs.
