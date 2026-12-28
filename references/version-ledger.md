# Version and Changelog Ledger

Use the [Wiki baseline](community-api-supplement.md) for implementation. Use this ledger for post-6.2 compatibility and official provenance. Official documentation establishes published API names; exact-target probes establish runtime behavior for their recorded scope. A changelog name alone establishes neither a signature nor behavior. Historical baseline checked July 18, 2026 (not a claim about the latest release): Windows/Steam `6.7.12` (announcement date appears as June 28 or June 29 by locale/time zone).

## Skin/Composer changes

| Version | Capability/change | Scope and status | Required handling |
|---|---|---|---|
| 6.2.22 | Sound Module | Composer skin module; changelog-confirmed, detailed properties absent from bundled API docs. | Inspect the target module panel; do not substitute `Audio:` behavior without evidence. |
| 6.3.32 | Bar Module for Key/Slide | Composer module; changelog-confirmed. | Confirm value range, direction, layer, and script-visible properties in the target. |
| 6.4.2 | TouchArea Module; edit basic parameters of default modules; edit existing Scene/Trigger | Composer/editor capabilities, not automatically Lua APIs. | Do not call them as globals; inspect generated modules/scenes/triggers. |
| 6.4.2 | `Game:WriteFile`, `Game:WriteFileChart` | Skin Lua names confirmed by changelog; bundled docs omit signatures. | Gate by version/capability. Target case confirms `Game:WriteFile(path, content)` only; do not invent `WriteFileChart` parameters. |
| 6.5.2 | `Game:PlayMeta(string)` | Official Basic lists speed, mod and judge, returning a number. | Confirm values per mode. Avoid applying speed twice. |
| 6.5.32 | `OnFinish()` | Official Free callback. | Declaring it changes result navigation. Verify other modes independently. |
| 6.6.2 | Video custom removal color | Composer video capability. | Confirm color format, tolerance, platform codec, and whether it is script-visible. |
| 6.6.2 | Fixed `Module.Alpha` getter always returning `0` | Runtime bug fix. | Treat reads on older versions as unreliable; cached original alpha may be safer after a target test. |
| 6.6.12 | `Game:CustomInfo()` | Official Basic reads replay data from ReportCustomInfo. | Check older replays. |
| 6.6.22 | `Game:FileHash(name)` and `Game:ReadChartCustom(name)` | Official Basic lists string returns. | See [chart identity](chart-identity.md) for the scoped Windows/Steam 6.7.12 Basic/Key MD5 match on .mc and .osu basenames. No-argument FileHash is invalid. Verify missing files and lookup rules separately. |
| 6.6.43 | `Network:DoRequest` and `OnResponse` | Official Free signatures below. | Confirm runtime delivery. Require explicit network intent. |
| 6.7.12 | No new skin Lua name in changelog; timing, osu!mania key-sound, and SV fixes | Compatibility baseline. | Re-test scripts that compensate for speed-mod timing, key sounds, or osu!mania SV; remove compensation only with before/after evidence. |

## Official document check

Checked 2026-12-28 against Mugzone/Documents commit `63cf43d`, dated 2026-02-27: [Basic](https://github.com/Mugzone/Documents/blob/63cf43dbd25ce8ea05e2e9df8a7b0128a70f51e0/Creator/Skin/Skin%20Script%20API%20Basic.md), [Free](https://github.com/Mugzone/Documents/blob/63cf43dbd25ce8ea05e2e9df8a7b0128a70f51e0/Creator/Skin/Skin%20Script%20API%20for%20Free%20Mode.md). These are official published contracts, not fresh game observations. The bundled historical extracts omit some entries. Keep [community additions](community-api-supplement.md) separate.

- Basic documents `ReportCustomInfo()` returning a string for replay, `Game:CustomInfo()` for retrieval and `Game:PlayMeta(key)` for speed/mod/judge. FileHash returns MD5. ReadFile searches skin before chart. The precise chart-prefix rule and a missing-file return are not specified there.
- Free documents optional `OnFinish()`. Defining it prevents automatic transition to results. Test the intended `Play:SetFinish()` path, guard repeated completion, and independently check quit/Retry/replay. Do not install an empty callback just to log completion in production.
- Free runtime only, outside Composer: `Network:DoRequest(tag, url, method, data)` uses strings, case-insensitive GET/POST, empty method defaults to GET. Data accepts a JSON object string or query string. The optional global `OnResponse(tag, content)` gets the same tag and raw success text or JSON error text with code/message. Without the callback there is no response delivery to the script. A nil Network.OnResponse is consistent with a global callback. Test mocked success, malformed error and delayed delivery before any authorized live request.
- The official Free note structure counts x from 1 and describes a centered Note root. The [Wiki](community-api-supplement.md#l2-free-mode) and its example differ on both points. Default to Wiki behavior for both, checking [lane mapping](xlua-runtime-contracts.md#values-and-callbacks) separately from screen coordinates.
- Free `Play:GetJudge()` uses 1–5 and 11–15 (Pro). Preserve the documented Easy through Hard labels. Do not derive this from PlayMeta judge or the hit-result enum.
- Neither checked skin page documents FindNoteByTimeV2, editor .elua callbacks, OnVarChange or a WriteFileChart signature. Absence here does not establish runtime absence.

## Documentation discipline

- Never derive a callable signature from a changelog name alone.
- Use the SKILL.md evidence labels. For `official` distinguish published signatures from changelog names. A `source` call site is static evidence. Reserve `host-verified` for the actual tested scope.
- For version-sensitive changes record only relevant fields: receiver/key, first listed version, signature evidence, callback, observed version/platform/mode, limitations and next check. Keep unverified fields unknown.
- For file output consult the [observed WriteFile call](runtime-deployment.md#file-output-and-json-reports). For speed use the PlayMeta row above. For chart identity use the [FileHash decision](chart-identity.md).
- Use `Game:IsVersionGE` where documented, plus protected capability lookup when newer APIs may be absent. A version check does not prove callback availability or argument shape.
- Keep skin APIs (`Game`, `Module`, `Audio`), Free Mode APIs (`Chart`, `Note`, `Play`, `Network`), Composer module types, and Editor plugin APIs separate.
- Do not treat `Editor:DoRequest`, editor `OnResponse`, `WriteFilePlugin`, or file-selection plugin APIs as skin Lua capabilities.
- For file/network APIs, verify path sandbox, encoding/binary behavior, overwrite rules, size limits, failure return, privacy, and whether calls are allowed in Composer, replay, AutoPlay, multiplayer, or result flow.

## Runtime probes by changed capability

Select only APIs and lifecycle paths the task changes or relies on. Probe writes/network calls require an authorized test target; do not run the whole list for ordinary Lua or documentation edits.

- `WriteFile*`: write a tiny unique file, read/verify it if supported, and confirm target directory and overwrite behavior.
- `PlayMeta`: record known keys, Lua types, values under no Mod and speed Mods, and unavailable-key behavior.
- `OnFinish`: mark invocation time/count across normal finish, retry, quit, replay, AutoPlay, and empty charts.
- `FileHash`: on the exact host, hash a known existing chart basename and compare it with an independently computed file MD5; probe a missing file separately and record path scope, return format, and failure behavior. Do not treat it as a no-argument current-chart hash getter.
- `Network`: test success, timeout, malformed response, non-2xx response, duplicate callback, response-size cap, and retry/reset cleanup without exposing secrets.
